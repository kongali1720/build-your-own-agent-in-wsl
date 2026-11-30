# Build Your Own Agent in WSL

A practical Python project for building, guarding, persisting, testing, and shipping a tool-calling AI agent inside **WSL (Windows Subsystem for Linux)**.

## Quick Start

```bash
cd ~/build-your-own-agent-in-wsl
source .venv/bin/activate
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="[https://api.openai.com/v1](https://api.openai.com/v1)"
export OPENAI_MODEL="gpt-4o-mini"

wsl-agent --help
python3 -m compileall -q agent tools memory examples tests
PYTHONPATH=. python3 -m pytest -v
Project Structure
Plaintext
build-your-own-agent-in-wsl/
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI for compileall and pytest
├── .venv/                      # Local Python virtual environment (ignored by Git)
├── .wiki/                      # Local clone of GitHub Wiki repository (ignored by Git)
├── agent/
│   ├── __init__.py
│   ├── cli.py                  # CLI entry point (`wsl-agent`), `.env` loader, and `--max-steps` clamping
│   └── loop.py                 # Iterative tool-calling loop, JSON argument parsing, and step limits
├── docs/
│   ├── 04-agent-loop.md        # Agent loop execution guide
│   ├── 05-memory.md            # Persistent memory guide
│   └── 06-ship.md              # Packaging, CLI execution, and verification guide
├── examples/
│   ├── 05_memory.py            # Multi-turn conversation example with `run_with_memory`
│   └── 06_ship.py              # CLI shipping and execution example
├── memory/
│   ├── __init__.py
│   └── store.py                # JSON-backed conversation store with `max_messages` trimming
├── tests/
│   └── test_agent_core.py      # Unit tests for guardrails, memory store, agent loop, and CLI
├── tools/
│   ├── __init__.py
│   └── guard.py                # Command allowlist, timeout handling, empty input guard, and output truncation
├── pyproject.toml              # Package metadata, dependencies, and `wsl-agent` console script
├── README.md                   # Project overview, folder structure, and roadmap
└── requirements.txt            # Python package dependencies
Roadmap
Phase 1 — Core Loop, Guardrails & Memory (Completed)
Implement iterative tool-calling loop (agent/loop.py) with JSON error recovery and max_steps clamping.

Enforce safe WSL command execution (tools/guard.py) with allowlisting, timeouts, and output truncation.

Add persistent JSON conversation history (memory/store.py) and run_with_memory example (examples/05_memory.py).

Set up unit tests (tests/test_agent_core.py) and GitHub Actions CI.

Phase 2 — Packaging, CLI & Wiki Documentation (Completed)
Expose wsl-agent CLI entry point (agent/cli.py and pyproject.toml) with --prompt, --max-steps, and --system-prompt flags.

Document shipping and verification steps in docs/06-ship.md.

Publish English Wiki pages, _Sidebar.md, and _Footer.md for kongali1720/build-your-own-agent-in-wsl.

Phase 3 — Observability & Tooling Expansion (Planned)
Add structured step and tool-call logging hooks for debugging multi-step runs.

Expand read-only diagnostic tools with strict JSON schema validation and tests.

Add configurable memory session namespaces and export/reset utilities.
