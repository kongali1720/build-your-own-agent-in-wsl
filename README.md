<p align="center">
  <img src="https://raw.githubusercontent.com/kongali1720/kongali1720/main/kongali1720-github-profile-banner.png" width="100%" alt="KONGALI1720 Cybersecurity and Engineering Banner">
</p>

<h1 align="center">🤖 BUILD YOUR OWN AGENT IN WSL</h1>

<p align="center">
  <b>BUILD · REASON · ACT · VERIFY</b><br />
  Build a simple AI agent from scratch on WSL. No heavy frameworks, no magic — just code, step by step.
</p>

<p align="center">
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-F7DF1E?style=for-the-badge&logo=opensourceinitiative&logoColor=black" alt="License: MIT" /></a>
  <a href="http://makeapullrequest.com"><img src="https://img.shields.io/badge/PRs-Welcome-2EA44F?style=for-the-badge&logo=github&logoColor=white" alt="PRs Welcome" /></a>
  <a href="https://github.com/kongali1720/build-your-own-agent-in-wsl/stargazers"><img src="https://img.shields.io/github/stars/kongali1720/build-your-own-agent-in-wsl?style=for-the-badge&logo=github&color=181717" alt="GitHub stars" /></a>
  <a href="https://github.com/kongali1720"><img src="https://img.shields.io/badge/Made_in-Indonesia-FF0000?style=for-the-badge" alt="Made in Indonesia" /></a>
  <a href="https://www.paypal.com/paypalme/bungtempong99"><img src="https://img.shields.io/badge/PayPal-bungtempong99-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="PayPal bungtempong99" /></a>
</p>

<p align="center">
  A hands-on, beginner-friendly tutorial to build a minimal AI agent from scratch on <strong>Windows Subsystem for Linux (WSL)</strong> — no LangChain, no LlamaIndex, no heavy frameworks. Just Python, an LLM API, and clean modular code.
</p>

---

## 🧠 Agent Loop Architecture

An AI agent runs a controlled <strong>Reason–Act–Observe</strong> loop backed by explicit message history, step bounds (<code>max_steps</code>), and host-side tool validation before executing local commands in WSL.

```mermaid
flowchart TD
    A[User Prompt + State] --> B[Build Messages: system + history]
    B --> C[Call LLM Chat Completions API]
    C --> D{Tool Calls Returned?}
    D -->|Yes: Act| E{Validate Tool & Args}
    E -->|Invalid / Blocked| F[Append Error Observation]
    E -->|Valid| G[Run Local WSL Tool with Timeout]
    G --> H[Append Tool Result to History]
    F --> H
    H --> I{Reached max_steps?}
    I -->|No| B
    I -->|Yes| J[Return Step-Limit Fallback]
    D -->|No: Finish| K[Return Final Answer]
```

- **Explicit loop bounds:** Cap iterations and command timeouts so broken tool calls cannot loop endlessly or waste API quota.
- **Host-side guardrails:** Validate tool names and JSON arguments before calling local WSL functions or `subprocess`.
- **Bounded memory:** Keep system instructions and relevant turns while trimming older entries to control token usage and latency.

---

## 📂 Repository Structure

```text
build-your-own-agent-in-wsl/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example
├── .gitignore
├── agent/
│   └── loop.py
├── tools/
│   └── guard.py
├── memory/
│   └── store.py
├── docs/
│   ├── 04-agent-loop.md
│   └── 05-memory.md
├── examples/
│   ├── 01_hello_wsl.py
│   ├── 02_first_call.py
│   ├── 03_tool_use.py
│   ├── 04_agent_loop.py
│   ├── 05_memory.py
│   └── 06_ship.py
└── tests/
    └── test_agent_core.py
```

---

## 🚀 Quick Start

```bash
git clone [https://github.com/kongali1720/build-your-own-agent-in-wsl.git](https://github.com/kongali1720/build-your-own-agent-in-wsl.git)
cd build-your-own-agent-in-wsl
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python examples/02_first_call.py
```

---

## 📚 Tutorial Outline

| Step | Topic | Guide | Example |
|---|---|---|---|
| 1 | Setup WSL + Python | [`docs/01-setup.md`](docs/01-setup.md) | `examples/01_hello_wsl.py` |
| 2 | Call an LLM API | [`docs/02-llm-call.md`](docs/02-llm-call.md) | `examples/02_first_call.py` |
| 3 | Tool use (function calling) | [`docs/03-tools.md`](docs/03-tools.md) | `examples/03_tool_use.py` |
| 4 | Agent loop (ReAct) | [`docs/04-agent-loop.md`](docs/04-agent-loop.md) | `examples/04_agent_loop.py` |
| 5 | Memory & state | [`docs/05-memory.md`](docs/05-memory.md) | `examples/05_memory.py` |
| 6 | Ship it | [`docs/06-ship.md`](docs/06-ship.md) | `examples/06_ship.py` |

---

## 🗺️ Roadmap

- [x] Repository scaffold and CI syntax check
- [x] Modular `agent/`, `tools/`, and `memory/` packages
- [x] Mermaid ReAct flowchart and documentation guides
- [x] Core unit tests in `tests/test_agent_core.py`

---

## 🤝 Contributing

Pull requests and issues are welcome. Open an issue first to discuss proposed changes or new exercises.

---

## 📄 License

Released under the [MIT License](LICENSE) © 2026 kongali1720.

---

<p align="center">
  <a href="https://www.paypal.com/paypalme/bungtempong99">
    <img src="https://img.shields.io/badge/☕_Support_Development_(PayPal)-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Support Development via PayPal" />
  </a><br /><br />
  Your support helps sustain development, improve documentation,<br />
  maintain existing projects, build new tools, and dedicate more time<br />
  to open-source work.<br /><br />
  <strong>BUILD · REASON · ACT · VERIFY</strong><br />
  <sub>KONGALI1720 — Open Source Ecosystem</sub>
</p>

---

## 📁 Project Structure

```text
build-your-own-agent-in-wsl/
├── .github/
│   └── workflows/
│       └── ci.yml              # GitHub Actions CI for compileall and pytest
├── .venv/                      # Local Python virtual environment (ignored by Git)
├── .wiki/                      # Local clone of GitHub Wiki repository (ignored by Git)
├── agent/
│   ├── __init__.py
│   ├── cli.py                  # CLI entry point (`wsl-agent`), `.env` loader, and `--max-steps` clamping
│   └── loop.py                 # Iterative tool-calling loop, JSON argument parsing, and step limits
├── docs/
│   ├── 04-agent-loop.md        # Agent loop execution guide
│   ├── 05-memory.md            # Persistent memory guide
│   └── 06-ship.md              # Packaging, CLI execution, and verification guide
├── examples/
│   ├── 05_memory.py            # Multi-turn conversation example with `run_with_memory`
│   └── 06_ship.py              # CLI shipping and execution example
├── memory/
│   ├── __init__.py
│   └── store.py                # JSON-backed conversation store with `max_messages` trimming
├── tests/
│   └── test_agent_core.py      # Unit tests for guardrails, memory store, agent loop, and CLI
├── tools/
│   ├── __init__.py
│   └── guard.py                # Command allowlist, timeout handling, empty input guard, and output truncation
├── pyproject.toml              # Package metadata, dependencies, and `wsl-agent` console script
├── README.md                   # Project overview, folder structure, and roadmap
└── requirements.txt            # Python package dependencies
🗺️ Roadmap
Phase 1 — Core Loop, Guardrails & Memory (Completed)
Implement iterative tool-calling loop (agent/loop.py) with JSON error recovery and max_steps clamping.

Enforce safe WSL command execution (tools/guard.py) with allowlisting, timeouts, and output truncation.

Add persistent JSON conversation history (memory/store.py) and run_with_memory example (examples/05_memory.py).

Set up unit tests (tests/test_agent_core.py) and GitHub Actions CI.

Phase 2 — Packaging, CLI & Wiki Documentation (Completed)
Expose wsl-agent CLI entry point (agent/cli.py and pyproject.toml) with --prompt, --max-steps, and --system-prompt flags.

Document shipping and verification steps in docs/06-ship.md.

Publish English Wiki pages, _Sidebar.md, and _Footer.md for kongali1720/build-your-own-agent-in-wsl.

Phase 3 — Observability & Tooling Expansion (Planned)
Add structured step and tool-call logging hooks for debugging multi-step runs.

Expand read-only diagnostic tools with strict JSON schema validation and tests.

Add configurable memory session namespaces and export/reset utilities.
