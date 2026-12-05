from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
import hmac
import hashlib
import os
import json
import httpx

app = FastAPI()

GITHUB_WEBHOOK_SECRET = os.environ["GITHUB_WEBHOOK_SECRET"]
GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
GITHUB_OWNER = os.environ["GITHUB_OWNER"]
GITHUB_REPO = os.environ["GITHUB_REPO"]


def verify_signature(payload_body: bytes, signature_header: str | None):
    if not signature_header:
        raise HTTPException(status_code=401, detail="X‑Hub‑Signature‑256 header missing")
    hash_object = hmac.new(
        GITHUB_WEBHOOK_SECRET.encode("utf‑8"),
        payload_body,
        hashlib.sha256
    )
    expected_signature = f"sha256={hash_object.hexdigest()}"
    if not hmac.compare_digest(expected_signature, signature_header):
        raise HTTPException(status_code=403, detail="Signature verification failed")


async def trigger_repository_dispatch(event_type: str, client_payload: dict):
    url = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}/dispatches"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }
    async with httpx.AsyncClient() as client:
        await client.post(
            url,
            headers=headers,
            json={
                "event_type": event_type,
                "client_payload": client_payload
            }
        )


@app.post("/webhooks/github")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    payload_body = await request.body()
    signature_header = request.headers.get("X‑Hub‑Signature‑256")
    event_type_header = request.headers.get("X‑GitHub‑Event")

    verify_signature(payload_body, signature_header)
    payload = json.loads(payload_body.decode("utf‑8"))

    if event_type_header == "ping":
        return {"status": "pong"}

    if event_type_header == "push":
        ref = payload.get("ref")
        commit_sha = payload.get("after")
        if ref in ["refs/heads/main", "refs/heads/develop"]:
            background_tasks.add_task(
                trigger_repository_dispatch,
                event_type="webhook_push_trigger",
                client_payload={
                    "ref": ref,
                    "commit_sha": commit_sha,
                    "repository": payload["repository"]["full_name"]
                }
            )

    if event_type_header == "pull_request":
        pr_action = payload.get("action")
        pr_number = payload["pull_request"]["number"]
        pr_base_branch = payload["pull_request"]["base"]["ref"]
        if pr_base_branch in ["main", "develop"]:
            background_tasks.add_task(
                trigger_repository_dispatch,
                event_type="webhook_pr_trigger",
                client_payload={
                    "pr_action": pr_action,
                    "pr_number": pr_number,
                    "base_branch": pr_base_branch
                }
            )

    return {"status": "accepted"}
