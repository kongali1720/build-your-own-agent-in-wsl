# 06 — Ship, Package, and Verify

## Package and CLI Entry Point

Configure `pyproject.toml` with the `wsl-agent` console script pointing to `agent.cli:main`:

```toml
[project.scripts]
wsl-agent = "agent.cli:main"
Activate the virtual environment and run the CLI help check:

Bash
source .venv/bin/activate
wsl-agent --help
Run a prompt with explicit step and system prompt options (requires OPENAI_API_KEY in .env or environment):

Bash
wsl-agent --prompt "Check current directory with pwd" --max-steps 3 --system-prompt "You are a concise WSL assistant."
Compile and Run Unit Tests
Verify bytecode compilation across all packages and execute pytest:

Bash
python3 -m compileall -q agent tools memory examples tests
PYTHONPATH=. python3 -m pytest tests/test_agent_core.py -v
