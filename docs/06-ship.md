
Step 6: Packaging & Shipping Your Agent
Once your agent loop and memory work reliably in WSL, turn it into a clean CLI command you can invoke from any directory.

What You Will Build
An executable CLI entrypoint (agent-wsl) with argument parsing (--prompt, --reset, --model).

Environment validation so missing .env or API keys fail fast with a clear message.

Runnable example in examples/06_ship.py.

Ship Checklist
[ ] API key loaded from environment (.env excluded via .gitignore)

[ ] Graceful handling of network/API errors and max loop iterations

[ ] Executable entrypoint tested inside WSL .venv

Run the Example
Bash
source .venv/bin/activate
python examples/06_ship.py --prompt "Check current directory and Python version"
