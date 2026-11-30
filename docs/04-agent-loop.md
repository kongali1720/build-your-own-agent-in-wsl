# Step 4: Agent Loop (ReAct)

An agent loop coordinates repeated LLM calls, tool validation, and tool observations until a final answer is returned or `max_steps` is reached.

## Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Loop as Agent Loop
    participant LLM as Chat Completions API
    participant Guard as Tool Guard (WSL)

    User->>Loop: Send prompt
    loop Up to max_steps
        Loop->>LLM: Send messages + tools schema
        LLM-->>Loop: Return assistant message or tool_calls
        alt Has tool_calls
            Loop->>Guard: Validate JSON args & allowlist
            Guard-->>Loop: Return observation or error
            Loop->>Loop: Append assistant + tool(tool_call_id) messages
        else No tool_calls
            Loop-->>User: Return final answer
        end
    end
    Loop-->>User: Return step-limit fallback
```

## Failure Modes & Mitigations

- **Infinite loops:** Cap iterations with `max_steps` and return clear error observations so the model can adjust.
- **Invalid JSON arguments:** Catch `json.JSONDecodeError` before tool execution instead of crashing the process.
- **Hung or huge outputs:** Enforce `subprocess` timeouts and truncate long outputs before adding them to message history.
