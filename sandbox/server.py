"""Runs Python code written by the model. Only the standard library, nothing to install.

The container around it has no network at all (network_mode: none), no secrets, a read-only disk and
hard limits. The backend talks to it over a Unix socket in a shared folder.

This server runs as root without any extra rights, and every program runs as `nobody` (uid 65534).
So a program cannot stop the server, read its memory or open the socket folder.

Protocol, one request per connection: one JSON line in, one JSON line out.
"""

import json
import os
import resource
import shutil
import signal
import socket
import subprocess
import tempfile
from pathlib import Path

SOCKET = Path("/run/sandbox/sandbox.sock")
NOBODY = 65534
MAX_CODE = 20_000
MAX_OUTPUT = 10_000
SECONDS = 5
MEMORY = 256 * 1024 * 1024
MAX_REQUEST = 100_000


def limits() -> None:
    """Runs in the new process, just before the program starts."""
    resource.setrlimit(resource.RLIMIT_CPU, (SECONDS, SECONDS))
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    resource.setrlimit(resource.RLIMIT_NPROC, (16, 16))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def kill_leftovers() -> None:
    """End everything that still runs as `nobody`, also programs that detached themselves."""
    child = os.fork()
    if child == 0:
        os.setgid(NOBODY)
        os.setuid(NOBODY)
        try:
            os.kill(-1, signal.SIGKILL)  # as nobody, this reaches only processes of nobody
        finally:
            os._exit(0)
    os.waitpid(child, 0)


def read_output(path: Path) -> str:
    with path.open("rb") as file:
        return file.read(MAX_OUTPUT).decode("utf-8", errors="replace")


def run(code: str) -> dict[str, object]:
    if len(code) > MAX_CODE:
        return {"status": "error", "stdout": "", "stderr": "The program is too long"}
    # The output goes to files that the server owns, so a flood cannot fill the server's memory
    with tempfile.TemporaryDirectory() as private:
        out, err = Path(private, "out"), Path(private, "err")
        work = tempfile.mkdtemp()
        os.chmod(work, 0o777)  # noqa: S103  (private to one run, deleted below)
        try:
            with out.open("wb") as stdout, err.open("wb") as stderr:
                process = subprocess.Popen(  # noqa: S603
                    ["/usr/local/bin/python", "-I", "-c", code],
                    stdin=subprocess.DEVNULL,
                    stdout=stdout,
                    stderr=stderr,
                    env={},
                    cwd=work,
                    user=NOBODY,
                    group=NOBODY,
                    extra_groups=[],
                    start_new_session=True,
                    preexec_fn=limits,  # noqa: PLW1509  (this server has one thread)
                )
                try:
                    status = "ok" if process.wait(timeout=SECONDS) == 0 else "error"
                except subprocess.TimeoutExpired:
                    status = "timeout"
            kill_leftovers()
            process.wait()
            return {"status": status, "stdout": read_output(out), "stderr": read_output(err)}
        finally:
            kill_leftovers()
            shutil.rmtree(work, ignore_errors=True)


def handle(connection: socket.socket) -> None:
    connection.settimeout(5)
    data = b""
    while not data.endswith(b"\n") and len(data) < MAX_REQUEST:
        part = connection.recv(65536)
        if not part:
            break
        data += part
    reply = run(str(json.loads(data)["code"]))
    connection.sendall(json.dumps(reply).encode() + b"\n")


def main() -> None:
    SOCKET.unlink(missing_ok=True)
    os.umask(0o007)  # the socket is for root and the backend's group only
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(str(SOCKET))
        server.listen(16)
        print("sandbox ready", flush=True)
        while True:  # one program at a time
            connection, _ = server.accept()
            with connection:
                try:
                    handle(connection)
                except (OSError, ValueError, KeyError, TypeError) as error:
                    print(f"request failed: {type(error).__name__}", flush=True)


if __name__ == "__main__":
    main()
