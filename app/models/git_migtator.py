"""Git mirror operations for the repository migrator (issue #64).

Security properties
- No shell: git runs through ``create_subprocess_exec`` with argv lists.
- Tokens never appear in argv, logs, or exception text. Auth is sent as a
  ``GIT_CONFIG_*`` header scoped to ``https://github.com/`` only.
- Only ``https://github.com/<owner>/<repo>`` is accepted, and
  ``GIT_ALLOW_PROTOCOL=https`` blocks ``ext::``, ``file://``, and ssh transports.
- Each git process has a hard timeout and is killed if the caller is cancelled.

Scope
- Heads and tags only. GitHub rejects ``refs/pull/*``, so those are not pushed.
- LFS objects are not handled here (see lfs.py in the migrator plan).
- The target repository should be new and empty; pushes are forced.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Final
from urllib.parse import urlsplit

from pydantic import SecretStr

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_S: Final[float] = 900.0
_GITHUB_HOST: Final[str] = "github.com"
_REPO_PATH: Final[re.Pattern[str]] = re.compile(
    r"/[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+?(?:\.git)?/?"
)
_USERINFO: Final[re.Pattern[str]] = re.compile(r"(https?://)[^/\s@]+@")
_MIRROR_REFSPECS: Final[tuple[str, ...]] = (
    "+refs/heads/*:refs/heads/*",
    "+refs/tags/*:refs/tags/*",
)


class GitCommandError(RuntimeError):
    """A git process exited non-zero. ``stderr`` is already redacted."""

    def __init__(self, operation: str, returncode: int, stderr: str) -> None:
        super().__init__(f"git {operation} failed with exit code {returncode}")
        self.operation = operation
        self.returncode = returncode
        self.stderr = stderr


@dataclass(frozen=True, slots=True)
class RepoRef:
    owner: str
    name: str

    @property
    def https_url(self) -> str:
        return f"https://{_GITHUB_HOST}/{self.owner}/{self.name}.git"

    @classmethod
    def parse(cls, url: str) -> RepoRef:
        """Validate an untrusted URL and return its owner and name.

        Raises ``ValueError`` for anything other than a plain GitHub HTTPS URL.
        """
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.hostname != _GITHUB_HOST or parts.port is not None:
            raise ValueError("only https://github.com repositories are supported")
        if parts.username or parts.password or parts.query or parts.fragment:
            raise ValueError("URL must not contain credentials, a query, or a fragment")
        if ".." in parts.path or not _REPO_PATH.fullmatch(parts.path):
            raise ValueError("URL must have the form https://github.com/<owner>/<repo>")
        owner, repo = parts.path.strip("/").split("/", 1)
        return cls(owner=owner, name=repo.removesuffix(".git"))


@dataclass(frozen=True, slots=True)
class GitAuth:
    token: SecretStr
    username: str = "x-access-token"

    def as_env(self) -> dict[str, str]:
        """Environment that sends the token to github.com only, keeping it out of argv."""
        credentials = f"{self.username}:{self.token.get_secret_value()}".encode()
        header = "Authorization: Basic " + base64.b64encode(credentials).decode("ascii")
        return {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"http.https://{_GITHUB_HOST}/.extraHeader",
            "GIT_CONFIG_VALUE_0": header,
        }


def _redact(text: str) -> str:
    return _USERINFO.sub(r"\1***@", text)


async def _run_git(
    operation: str,
    args: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    timeout: float = DEFAULT_TIMEOUT_S,
) -> None:
    child_env = {
        **os.environ,
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ALLOW_PROTOCOL": "https",
        **(env or {}),
    }
    proc = await asyncio.create_subprocess_exec(
        "git",
        *args,
        cwd=cwd,
        env=child_env,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        _, stderr_bytes = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except (TimeoutError, asyncio.CancelledError):
        with contextlib.suppress(ProcessLookupError):
            proc.kill()
        await proc.wait()
        raise

    returncode = await proc.wait()
    if returncode != 0:
        stderr = _redact(stderr_bytes.decode("utf-8", errors="replace")).strip()
        logger.error("git %s failed (exit %d): %s", operation, returncode, stderr[:500])
        raise GitCommandError(operation, returncode, stderr)


async def mirror_clone(source: RepoRef, dest: Path, *, auth: GitAuth | None = None) -> None:
    """Create a bare mirror of ``source`` at ``dest``. ``dest`` must not exist yet."""
    await _run_git(
        "clone",
        ["clone", "--mirror", "--quiet", "--", source.https_url, str(dest)],
        env=auth.as_env() if auth else None,
    )


async def mirror_push(mirror_dir: Path, target: RepoRef, *, auth: GitAuth) -> None:
    """Push all heads and tags from a local mirror to ``target``."""
    await _run_git(
        "push",
        ["push", "--quiet", target.https_url, *_MIRROR_REFSPECS],
        cwd=mirror_dir,
        env=auth.as_env(),
    )
