"""Sends code to the sandbox container. The code never runs in this process."""

import asyncio
import json
from typing import Literal, Protocol

from pydantic import BaseModel


class SandboxResult(BaseModel):
    status: Literal["ok", "error", "timeout"]
    stdout: str
    stderr: str


class SandboxUnavailable(Exception):
    """There is no fallback on purpose: without a sandbox, no code runs."""


class Sandbox(Protocol):
    async def run(self, code: str) -> SandboxResult: ...


class SocketSandbox:
    def __init__(self, socket_path: str, timeout_seconds: float) -> None:
        self._path = socket_path
        self._timeout = timeout_seconds

    async def run(self, code: str) -> SandboxResult:
        try:
            async with asyncio.timeout(self._timeout):
                reader, writer = await asyncio.open_unix_connection(self._path)
                try:
                    writer.write(json.dumps({"code": code}).encode() + b"\n")
                    await writer.drain()
                    # Output is limited to 10,000 bytes, but JSON escapes can make it longer
                    reply = await reader.read(-1)
                finally:
                    writer.close()
            return SandboxResult.model_validate_json(reply)
        except (OSError, TimeoutError, ValueError) as error:
            raise SandboxUnavailable(type(error).__name__) from error
