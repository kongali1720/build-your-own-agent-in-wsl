"""Minimal AI agent — completed step by step in docs/."""
import os
from dotenv import load_dotenv

load_dotenv()


def main():
    print("🤖 Agent starting...")
    print(f"Model: {os.getenv('LLM_MODEL', 'not set')}")


if __name__ == "__main__":
    main()
