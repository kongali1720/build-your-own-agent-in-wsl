# Step 5: Conversation Memory & State

A stateless agent forgets everything after a single turn. To build a useful WSL assistant, your agent needs **short-term message history** (within a session) and **persistent state** (saved to disk across runs).

## What You Will Build

- Sliding-window conversation memory so token usage stays bounded.
- JSON-backed state persistence so chat history survives terminal restarts.
- Runnable example in `examples/05_memory.py`.

## Core Concepts

1. **System Prompt + History Buffer:** Keep the `system` role at index `0` and trim oldest `user`/`assistant` pairs when history exceeds `max_messages`.
2. **Disk State (`memory_state.json`):** Serialize messages to JSON so you can resume a session or inspect past tool outputs.
3. **Reset / Clear State:** Provide a clean way to start fresh without deleting your code.

## Run the Example

```bash
source .venv/bin/activate
python examples/05_memory.py
