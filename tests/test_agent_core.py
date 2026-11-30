from __future__ import annotations

from pathlib import Path
import pytest

from memory.store import MemoryStore
from tools.guard import run_safe_wsl_command, truncate_output


def test_blocked_command() -> None:
    out = run_safe_wsl_command("rm -rf /tmp/test_agent_guard")
    assert out.startswith("Blocked:")


def test_allowed_command() -> None:
    out = run_safe_wsl_command("pwd")
    assert "Blocked:" not in out
    assert len(out) > 0


def test_truncate_output() -> None:
    out = truncate_output("x" * 100, limit=20)
    assert len(out) > 20
    assert "truncated" in out


def test_memory_store_roundtrip(tmp_path: Path) -> None:
    store = MemoryStore(tmp_path / "memory.json", max_messages=3)
    items = [{"role": "user", "content": f"m{i}"} for i in range(5)]
    store.save(items)
    loaded = store.load()
    assert len(loaded) == 3
    assert [x["content"] for x in loaded] == ["m2", "m3", "m4"]
