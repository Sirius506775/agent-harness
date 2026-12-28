"""Run a pilot with no network and file writes restricted to its working directory."""

import argparse
import os
import subprocess
import sys
import tempfile

SANDBOX = "/usr/bin/sandbox-exec"
PROFILE = """(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write* (subpath (param "PILOT_WORK_DIR")))
"""


def run(command):
    """Run the command only through the OS sandbox, with a fresh environment."""
    if sys.platform != "darwin":
        raise OSError("The offline runner requires macOS sandbox-exec.")

    work_dir = os.path.realpath(os.getcwd())
    with tempfile.TemporaryDirectory(prefix="agent-harness-", dir=work_dir) as directory:
        environment = {
            "HOME": directory,
            "TMPDIR": directory,
            "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        }
        result = subprocess.run(
            [SANDBOX, "-D", f"PILOT_WORK_DIR={work_dir}", "-p", PROFILE, *command],
            env=environment,
            stdin=subprocess.DEVNULL,
        )
    if result.returncode < 0:
        return 128 - result.returncode
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command or not os.path.isabs(command[0]):
        parser.error("Supply a command with an absolute executable path after --.")
    try:
        return run(command)
    except OSError as error:
        print(f"Offline runner: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
