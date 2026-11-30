import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("LLM_API_KEY"))
model = os.getenv("LLM_MODEL", "gpt-4o-mini")


def ask(prompt: str) -> str:
    r = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return r.choices[0].message.content


if __name__ == "__main__":
    print(ask("Explain what an AI agent is in one sentence."))
