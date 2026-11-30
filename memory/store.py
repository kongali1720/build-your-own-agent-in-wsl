from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class MemoryStore:
    def __init__(self, path: str | Path, max_messages: int = 40) -> None:
        self.path = Path(path)
        self.max_messages = max(2, max_messages)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        return data[-self.max_messages :]

    def save(self, messages: list[dict[str, Any]]) -> None:
        trimmed = messages[-self.max_messages :]
        self.path.write_text(json.dumps(trimmed, indent=2), encoding="utf-8")
