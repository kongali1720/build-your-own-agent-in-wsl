# Step 4: Agent Loop (ReAct)

An agent loop turns a single LLM request into an iterative **Reason–Act–Observe** cycle until the model produces a final answer or hits a configured safety ceiling.

## Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Loop as Agent Loop (WSL)
    participant LLM as LLM API
    participant Tool as Local WSL Tool

    User->>Loop: Submit prompt
    Loop->>Loop: Build messages (system + history)

    loop Up to max_steps
        Loop->>LLM: chat.completions.create(messages, tools)
        LLM-->>Loop: Response (content or tool_calls)

        alt Model requests tool execution
            Loop->>Loop: Validate tool name & JSON args
            alt Validation passes
                Loop->>Tool: Run command / function (with timeout)
                Tool-->>Loop: Return stdout / stderr / result
            else Validation fails
                Loop->>Loop: Build error observation string
            end
            Loop->>Loop: Append assistant tool_calls + tool(tool_call_id)
        else Final answer ready
            Loop-->>User: Return final response
        end
    end

    Loop-->>User: Return fallback if max_steps is reached
Common Failure Modes & Mitigations
Infinite tool loops: The model repeats failing tool calls across turns. Mitigate with a strict max_steps cap and clear, actionable error strings in tool outputs.

Malformed JSON tool arguments: Tool call arguments fail parsing or omit required parameters. Catch json.JSONDecodeError and schema errors cleanly so the model can self-correct on the next step.

Hung or oversized tool output: A local command stalls or prints thousands of lines that bloat prompt tokens. Enforce command timeout values and truncate long observations before appending to messages.

Missing tool_call_id correlation: Every tool result message must match its corresponding tool_call_id from the assistant message to keep conversation state valid for the API.

Unbounded context growth: Keeping every past turn indefinitely raises token cost and latency. Retain the system instructions and trim older turns when needed.
