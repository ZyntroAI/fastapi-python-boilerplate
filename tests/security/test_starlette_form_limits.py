
import pytest

from starlette.requests import Request
from starlette.exceptions import HTTPException


def make_request(body: bytes) -> Request:
    sent = False

    async def receive():
        nonlocal sent

        if not sent:
            sent = True
            return {
                "type": "http.request",
                "body": body,
                "more_body": False,
            }

        return {
            "type": "http.request",
            "body": b"",
            "more_body": False,
        }

    scope = {
        "type": "http",
        "asgi": {
            "version": "3.0",
            "spec_version": "2.3",
        },
        "method": "POST",
        "scheme": "http",
        "path": "/test",
        "raw_path": b"/test",
        "query_string": b"",
        "headers": [
            (
                b"content-type",
                b"application/x-www-form-urlencoded",
            )
        ],
        "server": ("testserver", 80),
        "client": ("testclient", 12345),
    }

    return Request(scope, receive)


@pytest.mark.anyio
async def test_urlencoded_form_field_limit():
    request = make_request(
        b"name=alice&role=developer&active=true"
    )

    with pytest.raises(HTTPException) as exc:
        async with request.form(max_fields=2):
            pass

    assert exc.value.status_code == 400


@pytest.mark.anyio
async def test_urlencoded_form_within_limit():
    request = make_request(
        b"name=alice&role=developer"
    )

    async with request.form(max_fields=2) as form:
        assert form["name"] == "alice"
        assert form["role"] == "developer"
