# Multi-Agent Workflow Pattern

If you're running multiple related chat threads that share context, here's one way to structure sequential visits with synthesis.

## The Pattern

Instead of visiting threads in arbitrary order:

1. **Visit coordinator first** — A thread designated to track overall progress
2. **Visit workers** — Threads doing specific subtasks
3. **Visit coordinator again** — To synthesize updates from workers

This works when your threads reference each other or share a common project context.

## Example Configuration

```json
[
    {
        "name": "project-coordinator",
        "url": "https://claude.ai/chat/...",
        "message": "Starting daily check-in. Review project status.",
        "tags": ["coordinator", "first-pass"]
    },
    {
        "name": "research-thread",
        "url": "https://claude.ai/chat/...",
        "message": "Continue research. Send findings to coordinator.",
        "tags": ["worker"]
    },
    {
        "name": "writing-thread", 
        "url": "https://claude.ai/chat/...",
        "message": "Continue draft. Note blockers for coordinator.",
        "tags": ["worker"]
    },
    {
        "name": "project-coordinator",
        "url": "https://claude.ai/chat/...",
        "message": "Workers complete. Synthesize updates and identify blockers.",
        "tags": ["coordinator", "synthesis"]
    }
]
```

Note: The coordinator appears twice — first to set context, last to synthesize.

## Implementation

The automator visits threads sequentially. By ordering your config file appropriately, you create the pattern without code changes.

For more complex workflows (conditional logic, parallel execution), consider building on top of the Python API rather than relying on config file ordering.

## When to Use This

- Multiple threads working on related tasks
- One thread needs to aggregate information from others
- You want a summary after all threads have been visited

## When NOT to Use This

- Threads are independent and don't share context
- You need real-time coordination (use an API-based messaging system instead)
- Order doesn't matter for your use case
