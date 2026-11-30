# Step 5: Memory & State

Persisting message history to disk lets an agent resume context across runs while keeping token growth bounded.

## Persistence Flow

```mermaid
flowchart LR
    A[Session Messages] --> B[Trim to max_messages]
    B --> C[Serialize JSON]
    C --> D[(state/memory.json)]
    D --> E[Load Recent Turns on Next Run]
```

## Key Trade-Offs

- **History length vs. cost:** Longer history improves continuity but increases input tokens and latency on every step.
- **Atomic vs. frequent writes:** Save after completed turns rather than on every intermediate token.
