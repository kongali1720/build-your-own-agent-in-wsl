"""Minimal AI agent — full ReAct loop.

Usage:
    cp .env.example .env   # isi LLM_API_KEY
    pip install -r requirements.txt
    python agent.py "What time is it now?"
"""
import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("LLM_API_KEY"))
model = os.getenv("LLM_MODEL", "gpt-4o-mini")


def get_time() -> str:
    return datetime.now().isoformat(timespec="seconds")


def add(a: float, b: float) -> str:
    return str(a + b)


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Return the current local time in ISO 8601 format.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "Add two numbers and return the result as a string.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First number"},
                    "b": {"type": "number", "description": "Second number"},
                },
                "required": ["a", "b"],
            },
        },
    },
]

TOOL_IMPL = {"get_time": get_time, "add": add}

SYSTEM = (
    "You are a helpful agent. Use tools when needed. "
    "When you have the final answer, reply with plain text and no tool calls."
)


def agent_loop(user_msg: str, max_steps: int = 6) -> str:
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user_msg},
    ]

    for step in range(max_steps):
        resp = client.chat.completions.create(
            model=model, messages=messages, tools=TOOLS
        )
        msg = resp.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            return msg.content or ""

        for call in msg.tool_calls:
            fn = TOOL_IMPL.get(call.function.name)
            if fn is None:
                result = f"Unknown tool: {call.function.name}"
            else:
                args = json.loads(call.function.arguments or "{}")
                try:
                    result = fn(**args)
                except Exception as e:
                    result = f"Tool error: {e}"
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result),
            })

    return "Reached max steps without a final answer."


def main():
    if len(sys.argv) > 1:
        q = " ".join(sys.argv[1:])
    else:
        q = input("You: ").strip() or "What time is it now?"
    print(agent_loop(q))


if __name__ == "__main__":
    main()
