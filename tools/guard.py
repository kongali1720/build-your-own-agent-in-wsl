from __future__ import annotations

import subprocess

ALLOWED_COMMANDS: set[str] = {"pwd", "ls", "whoami", "date", "uname"}
MAX_OUTPUT_CHARS: int = 2000


def truncate_output(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + f"\n... [truncated {len(cleaned) - limit} chars]"


def run_safe_wsl_command(command: str, timeout: int = 5) -> str:
    parts = command.strip().split()
    if not parts:
        return "Error: empty command."
    cmd_name = parts[0]
    if cmd_name not in ALLOWED_COMMANDS:
        return f"Blocked: command '{cmd_name}' is not in allowlist {sorted(ALLOWED_COMMANDS)}."
    try:
        proc = subprocess.run(
            parts,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return f"Error: command '{command}' timed out after {timeout}s."
    except OSError as exc:
        return f"Error: failed to execute command ({exc})."
    combined = (proc.stdout or "") + (f"\n[stderr]\n{proc.stderr}" if proc.stderr else "")
    return truncate_output(combined or "(no output)")
