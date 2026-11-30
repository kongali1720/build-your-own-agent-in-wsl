from __future__ import annotations

from dataclasses import dataclass
import importlib
from pathlib import Path
import subprocess
from typing import Any
import pytest

from agent import cli as agent_cli
from agent.loop import run_agent_loop
from memory.store import MemoryStore
from tools import guard as tool_guard
from tools.guard import run_safe_wsl_command, truncate_output

_memory_example = importlib.import_module("examples.05_memory")
run_with_memory = _memory_example.run_with_memory


@dataclass
class _FakeFunction:
    name: str
    arguments: str


@dataclass
class _FakeToolCall:
    id: str
    function: _FakeFunction


@dataclass
class _FakeMessage:
    content: str | None
    tool_calls: list[_FakeToolCall] | None = None


@dataclass
class _FakeChoice:
    message: _FakeMessage


@dataclass
class _FakeResponse:
    choices: list[_FakeChoice]


class _ScriptedCompletions:
    def __init__(self, scripted: list[_FakeResponse]) -> None:
        self._scripted = list(scripted)
        self.calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> _FakeResponse:
        self.calls.append(kwargs)
        if self._scripted:
            return self._scripted.pop(0)
        return _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(content="done"))])


class _FakeClient:
    def __init__(self, scripted: list[_FakeResponse]) -> None:
        self.chat = type("_Chat", (), {"completions": _ScriptedCompletions(scripted)})()


def test_blocked_command() -> None:
    out = run_safe_wsl_command("rm -rf /tmp/test_agent_guard")
    assert out.startswith("Blocked:")


def test_allowed_command() -> None:
    out = run_safe_wsl_command("pwd")
    assert "Blocked:" not in out
    assert len(out) > 0


def test_empty_command() -> None:
    assert run_safe_wsl_command("") == "Error: empty command."
    assert run_safe_wsl_command("   \t  ") == "Error: empty command."


def test_command_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    def _raise_timeout(*args: Any, **kwargs: Any) -> Any:
        raise subprocess.TimeoutExpired(cmd=args[0] if args else "pwd", timeout=1)

    monkeypatch.setattr(tool_guard.subprocess, "run", _raise_timeout)
    out = run_safe_wsl_command("pwd", timeout=1)
    assert "timed out after 1s" in out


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


def test_agent_loop_tool_call_and_answer() -> None:
    client = _FakeClient([
        _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(
            content=None,
            tool_calls=[_FakeToolCall(id="call_1", function=_FakeFunction(name="run_wsl_command", arguments='{"command": "pwd"}'))],
        ))]),
        _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(content="Directory checked."))]),
    ])
    seen: list[str] = []

    def handler(args: dict[str, Any]) -> str:
        seen.append(str(args.get("command", "")))
        return "/home/user/proj"

    result = run_agent_loop(
        client=client,
        model="fake-model",
        system_prompt="sys",
        user_prompt="check pwd",
        tools_schema=[],
        tool_handlers={"run_wsl_command": handler},
        max_steps=4,
    )
    assert result == "Directory checked."
    assert seen == ["pwd"]
    assert len(client.chat.completions.calls) == 2


def test_agent_loop_invalid_json_and_max_steps() -> None:
    client = _FakeClient([
        _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(
            content=None,
            tool_calls=[_FakeToolCall(id="call_bad", function=_FakeFunction(name="run_wsl_command", arguments="{bad-json"))],
        ))]),
        _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(
            content=None,
            tool_calls=[_FakeToolCall(id="call_2", function=_FakeFunction(name="run_wsl_command", arguments='{"command": "whoami"}'))],
        ))]),
    ])
    result = run_agent_loop(
        client=client,
        model="fake-model",
        system_prompt="sys",
        user_prompt="loop test",
        tools_schema=[],
        tool_handlers={"run_wsl_command": lambda args: "ok"},
        max_steps=2,
    )
    assert "maximum agent steps" in result
    tool_msgs = [m for m in client.chat.completions.calls[-1]["messages"] if m.get("role") == "tool"]
    assert len(tool_msgs) == 2
    assert any("invalid JSON" in str(m["content"]) for m in tool_msgs)


def test_run_with_memory_persists_turns(tmp_path: Path) -> None:
    mem_file = tmp_path / "mem.json"
    client1 = _FakeClient([_FakeResponse(choices=[_FakeChoice(message=_FakeMessage(content="First reply"))])])
    out1 = run_with_memory(client=client1, model="fake", system_prompt="Base sys", user_prompt="Hello 1", memory_path=mem_file)
    assert out1 == "First reply"

    client2 = _FakeClient([_FakeResponse(choices=[_FakeChoice(message=_FakeMessage(content="Second reply"))])])
    out2 = run_with_memory(client=client2, model="fake", system_prompt="Base sys", user_prompt="Hello 2", memory_path=mem_file)
    assert out2 == "Second reply"
    sys_sent = client2.chat.completions.calls[0]["messages"][0]["content"]
    assert "Hello 1" in sys_sent
    assert "First reply" in sys_sent


def test_cli_main_runs_and_prints(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    fake = _FakeClient([_FakeResponse(choices=[_FakeChoice(message=_FakeMessage(content="CLI answer"))])])
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(agent_cli, "create_openai_client", lambda api_key, base_url: fake)
    exit_code = agent_cli.main(["--prompt", "hi", "--max-steps", "3"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "CLI answer" in captured.out


def test_cli_custom_system_prompt_and_max_steps_clamping(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    fake = _FakeClient([
        _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(
            content=None,
            tool_calls=[_FakeToolCall(id="c1", function=_FakeFunction(name="run_wsl_command", arguments='{"command": "pwd"}'))],
        ))]),
        _FakeResponse(choices=[_FakeChoice(message=_FakeMessage(content="Clamped answer"))]),
    ])
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(agent_cli, "create_openai_client", lambda api_key, base_url: fake)
    monkeypatch.setattr(agent_cli, "run_safe_wsl_command", lambda cmd: "/workspace")
    exit_code = agent_cli.main(["--prompt", "inspect", "--max-steps", "0", "--system-prompt", "Strict security auditor"])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "maximum agent steps" in captured.out
    assert len(fake.chat.completions.calls) == 1
    assert fake.chat.completions.calls[0]["messages"][0]["content"] == "Strict security auditor"
