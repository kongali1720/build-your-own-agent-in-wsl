import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

STATE_FILE = Path(__file__).resolve().parent.parent / ".agent_memory.json"
MAX_HISTORY = 12


def load_memory(system_prompt: str) -> list[dict]:
    if STATE_FILE.exists():
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list) and data:
            return data
    return [{"role": "system", "content": system_prompt}]


def save_memory(messages: list[dict]) -> None:
    system_msg = messages[0]
    rest = messages[1:]
    if len(rest) > MAX_HISTORY:
        rest = rest[-MAX_HISTORY:]
    STATE_FILE.write_text(
        json.dumps([system_msg] + rest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def main() -> None:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key or api_key == "your_api_key_here":
        raise RuntimeError("Set OPENAI_API_KEY in .env before running.")

    client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)
    messages = load_memory("You are a concise, helpful WSL engineering assistant.")

    print("Memory agent ready. Type 'exit' to quit or 'clear' to reset memory.")
    while True:
        user_input = input("\nYou: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            break
        if user_input.lower() == "clear":
            if STATE_FILE.exists():
                STATE_FILE.unlink()
            messages = load_memory("You are a concise, helpful WSL engineering assistant.")
            print("Memory cleared.")
            continue

        messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(model=model, messages=messages)
        reply = response.choices[0].message.content or ""
        print(f"Agent: {reply}")
        messages.append({"role": "assistant", "content": reply})
        save_memory(messages)


if __name__ == "__main__":
    main()
