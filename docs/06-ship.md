# Step 6: Ship It & Run the CLI

Once the agent loop, tool guardrails, and memory store are in place, package the project cleanly and verify behavior through CLI commands and automated tests.

## Install & Run the CLI

Activate the virtual environment in WSL and install the project in editable mode:

```bash
cd ~/build-your-own-agent-in-wsl
source .venv/bin/activate
pip install -e . --no-build-isolation
```

Run the CLI directly via the `wsl-agent` console script or module path:

```bash
wsl-agent --prompt "Check current directory with pwd" --max-steps 4
python -m agent.cli --prompt "List files in the current directory" --max-steps 4
```

## Pre-Ship Checklist

- **Syntax & bytecode check:** `python -m compileall -q agent tools memory examples tests`
- **Unit test suite:** `PYTHONPATH=. pytest -v`
- **Git cleanliness:** Ensure `.env` and local runtime state files are ignored before pushing to `main`.
