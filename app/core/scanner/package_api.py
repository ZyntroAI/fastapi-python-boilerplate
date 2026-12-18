"""
PackageMonitor API — Trigger Scans • View Reports
Mount under api_router (/api/v1) so final path is /api/v1/package/*
"""
from __future__ import annotations

import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.api.deps import require_roles

router = APIRouter(
    prefix="/package",
    tags=["Package Monitor"],
    dependencies=[Depends(require_roles("admin"))],
)

LATEST_REPORT = (
    Path(__file__).parent.parent.parent.parent
    / "reports"
    / "package-monitor"
    / "latest.json"
)
SCAN_SCRIPT = Path(__file__).parent / "package_monitor.py"
SCAN_TIMEOUT_SECONDS = 120
MAX_OUTPUT_CHARS = 3000


# ─── Schemas ──────────────────────────────────
class IssueItem(BaseModel):
    severity: str
    category: str
    package: str
    message: str
    fix: str
    timestamp: str


class PackageReport(BaseModel):
    scanned_at: str
    status: str
    total_issues: int
    critical_count: int
    high_count: int
    issues: list[IssueItem]


# ─── Endpoints ────────────────────────────────
@router.get("/latest", response_model=PackageReport, summary="Latest scan result")
async def get_latest() -> PackageReport:
    if not LATEST_REPORT.exists():
        return PackageReport(
            scanned_at=datetime.now(timezone.utc).isoformat(),
            status="unknown",
            total_issues=0,
            critical_count=0,
            high_count=0,
            issues=[],
        )
    try:
        raw = await asyncio.to_thread(LATEST_REPORT.read_text, encoding="utf-8")
        data = json.loads(raw)
        return PackageReport.model_validate(data)
    except (OSError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to read latest package report",
        ) from exc


@router.post("/scan", summary="Run scan now")
async def trigger_scan() -> dict[str, object]:
    if not SCAN_SCRIPT.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan script not found",
        )

    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        str(SCAN_SCRIPT),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout_b, stderr_b = await asyncio.wait_for(
            proc.communicate(), timeout=SCAN_TIMEOUT_SECONDS
        )
    except asyncio.TimeoutError as exc:
        proc.kill()
        await proc.wait()
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=f"Package scan timed out after {SCAN_TIMEOUT_SECONDS}s",
        ) from exc

    stdout = stdout_b.decode("utf-8", errors="replace")
    stderr = stderr_b.decode("utf-8", errors="replace")
    combined = stdout if not stderr else f"{stdout}\n{stderr}".strip()

    return {
        "exit_code": proc.returncode,
        "status": "FAIL" if proc.returncode else "PASS",
        "output": combined[-MAX_OUTPUT_CHARS:],
    }
