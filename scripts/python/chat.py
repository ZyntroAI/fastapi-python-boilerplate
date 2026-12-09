"""Chat rooms: post and read messages, issue stream tickets, and stream events over SSE.

Browsers never hold the API key. Your backend exchanges the key for a short-lived ticket
(POST .../tickets) and gives the ticket to the widget. EventSource cannot send headers, so
the ticket travels in the query string. Each ticket is bound to one room and expires quickly.

Posting and streaming need cross-replica fan-out on this replica. Reading history needs only
the store. During an outage, a route that needs something unavailable returns 503.
"""

import time
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from services.sessions import ChatMessage
from services.tickets import issue_ticket, verify_ticket

from app.chat_events import chat_events
from app.core.config import Settings, get_settings
from app.core.security import AuthNotConfiguredError, require_api_key
from app.dependencies import ChatServiceDep, ConnectionsDep, fanout_ready, require_chat_fanout

router = APIRouter(prefix="/chat/rooms/{room_id}", tags=["chat"])
RoomId = Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,64}$")]


class ChatMessageIn(BaseModel):
    author: str = Field(min_length=1, max_length=64)
    text: str = Field(min_length=1, max_length=2000)


class ChatMessageOut(BaseModel):
    id: str
    room_id: str
    author: str
    text: str
    created_at: str


class TicketOut(BaseModel):
    ticket: str
    expires_in: int


def _out(message: ChatMessage) -> ChatMessageOut:
    return ChatMessageOut(
        id=message.id,
        room_id=message.room_id,
        author=message.author,
        text=message.text,
        created_at=message.created_at,
    )


@router.post(
    "/tickets",
    response_model=TicketOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)],
)
def create_ticket(
    room_id: RoomId,
    settings: Annotated[Settings, Depends(get_settings)],
) -> TicketOut:
    if settings.ticket_secret is None:
        raise AuthNotConfiguredError("ticket signing is not configured")
    ticket = issue_ticket(
        settings.ticket_secret.get_secret_value().encode("utf-8"),
        room_id,
        int(time.time()),
        settings.ticket_ttl_seconds,
    )
    return TicketOut(ticket=ticket, expires_in=settings.ticket_ttl_seconds)


@router.post(
    "/messages",
    response_model=ChatMessageOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key), Depends(require_chat_fanout)],
)
async def post_message(
    room_id: RoomId,
    payload: ChatMessageIn,
    chat: ChatServiceDep,
) -> ChatMessageOut:
    return _out(await chat.post(room_id, payload.author, payload.text))


@router.get(
    "/messages",
    response_model=list[ChatMessageOut],
    dependencies=[Depends(require_api_key)],
)
async def list_messages(
    room_id: RoomId,
    chat: ChatServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[ChatMessageOut]:
    return [_out(message) for message in await chat.history(room_id, limit)]


@router.get("/events", response_model=None, dependencies=[Depends(require_chat_fanout)])
async def stream_events(
    request: Request,
    room_id: RoomId,
    ticket: Annotated[str, Query(min_length=1, max_length=512)],
    settings: Annotated[Settings, Depends(get_settings)],
    connections: ConnectionsDep,
) -> StreamingResponse:
    if settings.ticket_secret is None:
        raise AuthNotConfiguredError("ticket signing is not configured")
    verify_ticket(
        settings.ticket_secret.get_secret_value().encode("utf-8"),
        ticket,
        room_id,
        int(time.time()),
    )
    return StreamingResponse(
        chat_events(
            connections,
            room_id,
            settings.sse_heartbeat_seconds,
            is_fanout_ready=lambda: fanout_ready(request),
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
