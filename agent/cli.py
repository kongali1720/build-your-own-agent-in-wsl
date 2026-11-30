from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Any

from agent.loop import run_agent_loop
from tools.guard import run_safe_wsl_command


def _load_env_file(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, val = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip("'").strip('"'))


TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "run_wsl_command",
            "description": "Run an allowlisted read-only command in WSL (pwd, ls, whoami, date, uname).",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "Allowlisted command to execute in WSL.",
                    }
                },
                "required": ["command"],
            },
        },
    }
]


def _handle_run_wsl_command(args: dict[str, Any]) -> str:
    return run_safe_wsl_command(str(args.get("command", "")))


def create_openai_client(api_key: str, base_url: str) -> Any:
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Install openai package first: pip install openai") from exc
    return OpenAI(api_key=api_key, base_url=base_url)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the WSL AI agent from the command line.")
    parser.add_argument("--prompt", required=True, help="Prompt sent to the agent.")
    parser.add_argument("--max-steps", type=int, default=5, help="Maximum agent loop steps (default: 5).")
    parser.add_argument("--system-prompt", default="You are a concise, helpful WSL assistant.", help="System instruction.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    _load_env_file(Path(".env"))
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY in environment or .env")
    client = create_openai_client(api_key=api_key, base_url=base_url)
    output = run_agent_loop(
        client=client,
        model=model,
        system_prompt=args.system_prompt,
        user_prompt=args.prompt,
        tools_schema=TOOLS_SCHEMA,
        tool_handlers={"run_wsl_command": _handle_run_wsl_command},
        max_steps=max(1, args.max_steps),
    )
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
