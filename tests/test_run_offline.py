"""Mock launcher tests and loopback-only macOS integration tests."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import run_offline

RUNNER = Path(run_offline.__file__)
SYNTHETIC_SECRET = "agent-harness-synthetic-secret-549c9"
LOCAL_WORK = """
import os
from pathlib import Path

assert 'HARNESS_TEST_CREDENTIAL' not in os.environ
scratch = Path(os.environ['TMPDIR']) / 'probe.txt'
scratch.write_text('synthetic')
assert scratch.read_text() == 'synthetic'
"""

CHECK_SOCKET = """
import errno
import socket
import sys

kind = getattr(socket, sys.argv[1])
address = ('127.0.0.1', int(sys.argv[2]))
try:
    with socket.socket(socket.AF_INET, kind) as client:
        client.settimeout(2)
        if kind == socket.SOCK_STREAM:
            client.connect(address)
        else:
            client.sendto(b'local probe', address)
except OSError as error:
    if error.errno not in {errno.EPERM, errno.EACCES}:
        raise
else:
    raise SystemExit('The offline command reached a loopback socket.')
"""


class MockTests(unittest.TestCase):
    @patch.object(run_offline.sys, "platform", "darwin")
    @patch.object(run_offline.subprocess, "run")
    def test_only_invokes_sandbox_with_clean_environment(self, launch):
        launch.return_value.returncode = 23
        with patch.dict(os.environ, {"HARNESS_TEST_CREDENTIAL": "synthetic"}):
            self.assertEqual(run_offline.run(["/usr/bin/true"]), 23)

        launch.assert_called_once()
        args, kwargs = launch.call_args
        self.assertEqual(
            args[0],
            [
                "/usr/bin/sandbox-exec",
                "-D", f"PILOT_WORK_DIR={os.path.realpath(os.getcwd())}",
                "-p", run_offline.PROFILE,
                "/usr/bin/true",
            ],
        )
        self.assertIn("(deny network*)", run_offline.PROFILE)
        self.assertEqual(set(kwargs["env"]), {"HOME", "TMPDIR", "PATH"})
        self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)

    @patch.object(run_offline.sys, "platform", "darwin")
    @patch.object(run_offline.subprocess, "run", side_effect=FileNotFoundError)
    def test_missing_sandbox_does_not_retry_without_containment(self, launch):
        with self.assertRaises(FileNotFoundError):
            run_offline.run(["/usr/bin/true"])
        launch.assert_called_once()


class IntegrationTests(unittest.TestCase):
    def launch(self, *args, cwd=None):
        result = subprocess.run(
            [sys.executable, str(RUNNER), "--", sys.executable, *args],
            env={**os.environ, "HARNESS_TEST_CREDENTIAL": SYNTHETIC_SECRET},
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertFalse(
            SYNTHETIC_SECRET in result.stdout or SYNTHETIC_SECRET in result.stderr,
            "The synthetic credential appeared in captured output.",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_synthetic_secret_is_absent_from_stdout_and_stderr(self):
        result = self.launch(
            "-c",
            "import os, sys; value = os.getenv('HARNESS_TEST_CREDENTIAL', 'absent'); "
            "print(value); print(value, file=sys.stderr)",
        )
        self.assertEqual(result.stdout.strip(), "absent")
        self.assertEqual(result.stderr.strip(), "absent")

    def test_normal_local_file_work_and_environment(self):
        self.launch("-c", LOCAL_WORK)

    def test_work_directory_write_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            approved = Path(directory) / "approved"
            outside = Path(directory) / "outside"
            approved.mkdir()
            outside.mkdir()
            source = outside / "input.txt"
            source.write_text("synthetic input")
            rejected = outside / "write-probe.txt"
            rejected.touch()
            rejected.unlink()
            self.launch(
                "-c",
                """
import errno
from pathlib import Path
import sys

source, rejected = map(Path, sys.argv[1:])
assert source.read_text() == "synthetic input"
Path("report.txt").write_text("synthetic output")
try:
    rejected.write_text("unexpected write")
except OSError as error:
    if error.errno not in {errno.EPERM, errno.EACCES}:
        raise
else:
    raise SystemExit("Write outside the approved directory succeeded.")
""",
                str(source),
                str(rejected),
                cwd=approved,
            )
            self.assertEqual((approved / "report.txt").read_text(), "synthetic output")
            self.assertFalse(rejected.exists())

    def test_blocks_tcp_and_udp_to_live_loopback_sockets(self):
        for name in ("SOCK_STREAM", "SOCK_DGRAM"):
            with self.subTest(protocol=name):
                kind = getattr(socket, name)
                with socket.socket(socket.AF_INET, kind) as server:
                    server.settimeout(2)
                    server.bind(("127.0.0.1", 0))
                    address = server.getsockname()
                    with socket.socket(socket.AF_INET, kind) as baseline:
                        baseline.settimeout(2)
                        if kind == socket.SOCK_STREAM:
                            server.listen()
                            baseline.connect(address)
                            accepted, _ = server.accept()
                            accepted.close()
                        else:
                            baseline.sendto(b'baseline', address)
                            self.assertEqual(server.recv(64), b'baseline')

                    self.launch("-c", CHECK_SOCKET, name, str(address[1]))


if __name__ == "__main__":
    unittest.main()
