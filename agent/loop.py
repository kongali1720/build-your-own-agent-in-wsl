from __future__ import annotations

import json
from typing import Any, Callable

ToolHandler = Callable[[dict[str, Any]], str]


def run_agent_loop(
    client: Any,
    model: str,
    system_prompt: str,
    user_prompt: str,
    tools_schema: list[dict[str, Any]],
    tool_handlers: dict[str, ToolHandler],
    max_steps: int = 5,
) -> str:
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    for _ in range(max(1, max_steps)):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools_schema,
        )
        msg = response.choices[0].message
        tool_calls = getattr(msg, "tool_calls", None) or []

        assistant_entry: dict[str, Any] = {
            "role": "assistant",
            "content": msg.content or "",
        }
        if tool_calls:
            assistant_entry["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                }
                for tc in tool_calls
            ]
        messages.append(assistant_entry)

        if not tool_calls:
            return msg.content or ""

        for tc in tool_calls:
            name = tc.function.name
            raw_args = tc.function.arguments or "{}"
            handler = tool_handlers.get(name)
            if handler is None:
                observation = f"Error: unknown tool '{name}'."
            else:
                try:
                    parsed_args = json.loads(raw_args)
                    if not isinstance(parsed_args, dict):
                        observation = "Error: tool arguments must be a JSON object."
                    else:
                        observation = handler(parsed_args)
                except json.JSONDecodeError as exc:
                    observation = f"Error: invalid JSON arguments ({exc})."
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": observation,
            })

    return "Stopped: reached maximum agent steps without a final answer."
