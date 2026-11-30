from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from agent.loop import run_agent_loop
from memory.store import MemoryStore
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


def run_with_memory(
    client: Any,
    model: str,
    system_prompt: str,
    user_prompt: str,
    memory_path: str | Path = "state/memory.json",
    max_steps: int = 5,
    max_messages: int = 40,
) -> str:
    store = MemoryStore(memory_path, max_messages=max_messages)
    prior_history = store.load()
    combined_system = system_prompt
    if prior_history:
        formatted_prior = "\n".join(
            f"- {item.get('role', 'unknown')}: {item.get('content', '')}"
            for item in prior_history[-10:]
        )
        combined_system = f"{system_prompt}\n\nRecent prior turns:\n{formatted_prior}"

    answer = run_agent_loop(
        client=client,
        model=model,
        system_prompt=combined_system,
        user_prompt=user_prompt,
        tools_schema=TOOLS_SCHEMA,
        tool_handlers={"run_wsl_command": _handle_run_wsl_command},
        max_steps=max_steps,
    )
    updated = prior_history + [
        {"role": "user", "content": user_prompt},
        {"role": "assistant", "content": answer},
    ]
    store.save(updated)
    return answer


def main() -> None:
    _load_env_file(Path(".env"))
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    if not api_key:
        raise RuntimeError("Missing OPENAI_API_KEY in environment or .env")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Install openai package first: pip install openai") from exc
    client = OpenAI(api_key=api_key, base_url=base_url)
    reply = run_with_memory(
        client=client,
        model=model,
        system_prompt="You are a helpful WSL assistant with persistent memory.",
        user_prompt="Check current directory with pwd and remember this session.",
    )
    print(reply)


if __name__ == "__main__":
    main()
