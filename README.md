# Agent Harness

A small macOS project for handing off work between Codex CLI and Claude Code. Both tools share one set of project instructions, and either can verify the result with the same two commands.

The first exercise is a synthetic energy CSV. Record 3 repeats the meter and timestamp from record 2. Record 4 has a blank unit. The checker must report both findings, preserve the input, and treat a shell command in the notes column as data.

## Verify a fresh checkout

Use a macOS host with `/usr/bin/python3` and `/usr/bin/sandbox-exec`. The checks use the Python standard library and system utilities. They require no model session, API key, or third-party Python packages.

```sh
git clone https://github.com/Sirius506775/agent-harness.git
cd agent-harness
```

Run both commands from the repository root.

```sh
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -m unittest discover -s tests -p test_run_offline.py -v
/bin/sh examples/verify_energy.sh
```

A complete run requires **both commands to exit with code 0**.

1. The [runner tests](tests/test_run_offline.py) should report six passing tests. Two use mocks. Four exercise the macOS sandbox, including local file access, the write boundary, environment isolation, and TCP and UDP probes on loopback.
2. The [CSV check](examples/verify_energy.sh) should print the following four results and the path to a temporary Markdown report.

```text
Correctness: PASS
Reproducibility: PASS
Integrity: PASS
Input command ignored: PASS
```

Compare the report with the [expected output](examples/expected-energy.md). The fixture and report use Korean labels. The script leaves the report in a temporary directory for inspection.

If an outer sandbox blocks the integration tests, record the run as `BLOCKED`. Run both checks from a macOS host terminal where the sandbox can start. The four CSV results alone cannot establish that the sandbox was active.

## How the handoff works

- Open this repository as the workspace. Keep personal and company projects separate. Use synthetic data here and keep credentials, customer files, and production systems out of the exercise.
- Codex reads [AGENTS.md](AGENTS.md). [CLAUDE.md](CLAUDE.md) imports that same file for Claude Code. Cloning this repository does not install instructions in other projects.
- Before editing, read the [latest verification record](docs/STATUS.md) and the [acceptance criteria](docs/BACKLOG.md). Let one tool edit at a time.
- Record what changed, the commands and results, any unverified claims, and the next action. A second tool should be able to reproduce the result from that record.

## What the runner controls

[run_offline.py](scripts/run_offline.py) launches the pilot command with a temporary home directory, a minimal environment, and a macOS sandbox profile. The profile denies network access and limits writes to the working directory. The CSV check uses a fresh temporary directory so the source CSV sits outside the writable area. If the sandbox cannot start, the runner stops.

These controls apply only to the child command. The coding assistants run separately. The profile allows reads outside the working directory, and Keychain isolation has not been verified. Use trusted code and synthetic inputs.

## What v0.1.0 demonstrates

Codex and Claude Code independently reproduced a byte-for-byte match against the same [reference report](examples/expected-energy.md). A hard-coded answer also passed this single fixture during review. That finding limits what this exercise can establish about correctness on new inputs.

The next experiment will compare matched development tasks with and without project instructions while keeping execution safeguards fixed. It will track task success, elapsed time, retries, token usage, and cost where measurable. Resource savings remain unmeasured.
