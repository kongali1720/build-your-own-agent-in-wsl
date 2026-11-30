import os
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("LLM_API_KEY"))
model = os.getenv("LLM_MODEL", "gpt-4o-mini")


def get_time() -> str:
    return datetime.now().isoformat(timespec="seconds")


TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "Return current local time ISO 8601.",
        "parameters": {"type": "object", "properties": {}},
    },
}]
TOOL_IMPL = {"get_time": get_time}


def run(msg: str) -> str:
    messages = [{"role": "user", "content": msg}]
    r = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)
    m = r.choices[0].message
    if m.tool_calls:
        for c in m.tool_calls:
            messages.append(m)
            messages.append({
                "role": "tool",
                "tool_call_id": c.id,
                "content": TOOL_IMPL[c.function.name](),
            })
        r = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)
        return r.choices[0].message.content
    return m.content


if __name__ == "__main__":
    print(run("What time is it right now?"))
