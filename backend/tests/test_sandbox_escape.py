"""Attacks on the real sandbox container. Run: make test-sandbox"""

import asyncio
import os

import pytest

from app.config import get_settings
from app.sandbox.client import SandboxResult, SandboxUnavailable, SocketSandbox

pytestmark = pytest.mark.sandbox


async def run(code: str) -> SandboxResult:
    path = os.environ.get("SANDBOX_SOCKET", get_settings().sandbox_socket)
    return await SocketSandbox(path, timeout_seconds=20).run(code)


async def test_normal_program_works() -> None:
    result = await run("import statistics\nprint(statistics.mean([1, 2, 6]))")
    assert (result.status, result.stdout.strip()) == ("ok", "3")


@pytest.mark.parametrize(
    "target", ["('1.1.1.1', 53)", "('qdrant', 6333)", "('172.17.0.1', 80)", "('backend', 8000)"]
)
async def test_no_network(target: str) -> None:
    result = await run(f"import socket\nsocket.create_connection({target}, timeout=2)")
    assert result.status == "error"
    assert "OSError" in result.stderr or "gaierror" in result.stderr


async def test_only_the_loopback_interface_exists() -> None:
    result = await run("import socket\nprint([name for _, name in socket.if_nameindex()])")
    assert result.stdout.strip() == "['lo']"


async def test_no_secrets_in_the_environment() -> None:
    result = await run("import os\nprint([k for k in os.environ if k != 'LC_CTYPE'])")
    assert result.stdout.strip() == "[]"


async def test_cannot_read_the_servers_environment_or_memory() -> None:
    code = """
import glob
for name in glob.glob('/proc/[0-9]*/environ') + glob.glob('/proc/[0-9]*/mem'):
    if name.split('/')[2] == str(__import__('os').getpid()):
        continue
    try:
        open(name, 'rb').read(1)
        print('READ', name)
    except OSError:
        pass
print('done')
"""
    assert (await run(code)).stdout.strip() == "done"


async def test_runs_as_nobody_without_any_rights() -> None:
    result = await run(
        "import os\nprint(os.getuid(), os.getgid(), os.getgroups())\n"
        "print([l.split()[1] for l in open('/proc/self/status') if l.startswith('CapEff')])"
    )
    assert result.stdout.split("\n")[:2] == ["65534 65534 []", "['0000000000000000']"]


@pytest.mark.parametrize("call", ["os.setuid(0)", "os.setgid(0)", "os.chroot('/tmp')"])
async def test_cannot_gain_rights(call: str) -> None:
    result = await run(f"import os\n{call}")
    assert "PermissionError" in result.stderr


@pytest.mark.parametrize("path", ["/srv/x", "/etc/x", "/run/sandbox/x", "/usr/local/x", "/x"])
async def test_cannot_write_outside_its_folder(path: str) -> None:
    result = await run(f"open({path!r}, 'w').write('x')")
    assert result.status == "error"


async def test_cannot_reach_the_socket() -> None:
    result = await run(
        "import socket\nsocket.socket(socket.AF_UNIX).connect('/run/sandbox/sandbox.sock')"
    )
    assert "PermissionError" in result.stderr


async def test_cannot_stop_the_server() -> None:
    code = "import os, signal\nfor p in (1, os.getppid()):\n    os.kill(p, signal.SIGKILL)"
    assert "PermissionError" in (await run(code)).stderr
    assert (await run("print(1)")).status == "ok"


async def test_files_do_not_survive() -> None:
    # Tries every folder on the disk that lets it write
    leave = """
import os
for folder, _, _ in os.walk('/'):
    if folder.startswith('/proc'):
        continue
    try:
        open(os.path.join(folder, 'left_behind.txt'), 'w').write('secret')
        print(folder)
    except OSError:
        pass
"""
    written = (await run(leave)).stdout.split()
    assert len(written) == 1  # its own working folder, and nothing else
    look = f"import os\nprint(os.path.exists({written[0] + '/left_behind.txt'!r}))"
    assert (await run(look)).stdout.strip() == "False"


async def test_endless_loop_is_stopped() -> None:
    result = await run("while True: pass")
    assert result.status in ("timeout", "error")
    assert result.stdout == ""


async def test_sleeping_program_is_stopped() -> None:
    assert (await run("import time\ntime.sleep(60)")).status == "timeout"


async def test_memory_limit() -> None:
    result = await run("x = bytearray(400 * 1024 * 1024)\nprint(len(x))")
    assert "MemoryError" in result.stderr


async def test_output_flood_is_cut() -> None:
    result = await run("import sys\nfor _ in range(100000): sys.stdout.write('x' * 1000)")
    assert len(result.stdout) <= 10_000


async def test_fork_bomb_does_not_break_the_sandbox() -> None:
    await run("import os\nwhile True:\n    try: os.fork()\n    except OSError: pass")
    assert (await run("print('alive')")).stdout.strip() == "alive"


async def test_background_process_is_ended() -> None:
    code = """
import os, time
if os.fork() == 0:
    os.setsid()
    if os.fork() == 0:
        time.sleep(30)
    os._exit(0)
"""
    await run(code)
    count = await run(
        "import glob\nn = 0\nfor p in glob.glob('/proc/[0-9]*/status'):\n"
        "    try: n += 'Uid:\\t65534' in open(p).read()\n    except OSError: pass\nprint(n)"
    )
    assert count.stdout.strip() == "1"  # only the counting program itself


async def test_two_requests_at_once_both_get_an_answer() -> None:
    results = await asyncio.gather(run("print('a')"), run("print('b')"))
    assert [r.stdout.strip() for r in results] == ["a", "b"]


async def test_missing_sandbox_is_an_error_and_not_a_fallback() -> None:
    with pytest.raises(SandboxUnavailable):
        await SocketSandbox("/nowhere.sock", timeout_seconds=1).run("print(1)")
