from __future__ import annotations

import os
from pathlib import Path

from agent.cli import main as cli_main


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, val = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip("'").strip('"'))


def main() -> int:
    _load_env_file(Path(".env"))
    default_prompt = os.getenv("AGENT_SHIP_PROMPT", "Check current directory with pwd and summarize.")
    return cli_main(["--prompt", default_prompt, "--max-steps", "4"])


if __name__ == "__main__":
    raise SystemExit(main())
