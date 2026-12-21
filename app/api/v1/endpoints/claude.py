# app/api/v1/endpoints/claude.py
import json
import logging
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.api.deps import CurrentPrincipal
from app.api.rate_limit import rate_limit_by_ip
from app.config import get_settings
from app.services.claude import ClaudeService, UpstreamAIError

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/claude", tags=["claude"])


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=20_000)


class ChatIn(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=100)
    system: str | None = Field(default=None, max_length=4_000)
    max_tokens: int = Field(default=1024, ge=1, le=4096)


def get_claude(request: Request) -> ClaudeService:
    if request.app.state.anthropic is None:
        raise HTTPException(status_code=503, detail="AI provider not configured")
    return ClaudeService(
        request.app.state.anthropic,
        default_model=get_settings().anthropic_default_model,
    )


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post(
    "/chat/stream",
    dependencies=[Depends(rate_limit_by_ip("claude", limit=20, window=60))],
)
async def chat_stream(
    body: ChatIn,
    principal: CurrentPrincipal,
    claude: Annotated[ClaudeService, Depends(get_claude)],
) -> StreamingResponse:
    async def event_stream():
        try:
            async for chunk in claude.stream_text(
                messages=[m.model_dump() for m in body.messages],
                system=body.system,
                max_tokens=body.max_tokens,
            ):
                yield _sse("delta", {"text": chunk})
            yield _sse("done", {})
        except UpstreamAIError as exc:
            logger.warning("claude_stream_upstream_error", exc_info=exc)
            yield _sse("error", {"message": "Upstream service error"})
        except Exception:
            logger.exception("claude_stream_unexpected")
            yield _sse("error", {"message": "Internal error"})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
