import argparse
import os
import subprocess
import sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def run_bash(command: str) -> str:
completed = subprocess.run(
["bash", "-lc", command],
capture_output=True,
text=True,
timeout=15,
)
output = (completed.stdout or "") + (completed.stderr or "")
return output.strip() or "(no output)"

def build_agent(prompt: str, model: str, max_steps: int = 5) -> str:
api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")
if not api_key:
raise RuntimeError("Missing OPENAI_API_KEY in environment or .env")

client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)
messages = [
    {
        "role": "system",
        "content": (
            "You are a practical WSL CLI agent. Prefix a command with 'CMD: ' "
            "when you need to run a safe read-only shell check, or answer directly."
        ),
    },
    {"role": "user", "content": prompt},
]

for _ in range(max_steps):
    res = client.chat.completions.create(model=model, messages=messages)
    content = (res.choices[0].message.content or "").strip()
    if content.startswith("CMD:"):
        cmd = content.removeprefix("CMD:").strip()
        obs = run_bash(cmd)
        messages.append({"role": "assistant", "content": content})
        messages.append({"role": "user", "content": f"Tool output:\n{obs}"})
    else:
        return content

return "Reached maximum reasoning steps without a final answer."
def main() -> None:
parser = argparse.ArgumentParser(description="Shipped WSL Agent CLI")
parser.add_argument("--prompt", required=True, help="Task or question for the agent")
parser.add_argument("--model", default=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), help="Model name")
args = parser.parse_args()

try:
    answer = build_agent(prompt=args.prompt, model=args.model)
    print(answer)
except Exception as exc:
    print(f"Error: {exc}", file=sys.stderr)
    sys.exit(1)
if name == "main":
main()
