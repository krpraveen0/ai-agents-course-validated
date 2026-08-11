# Module 3 — Types of AI Agents (validated code)

The Notion module walks through six architecture patterns using tiny code
*fragments* — some call `run_tool()` or `call_model()` without ever defining
them, since the point there is to show the shape, not hand you a script.

This folder turns each fragment into a complete, runnable script so the
patterns can actually be executed and compared side by side, not just read.

## Files

| File | Pattern | What it proves when run |
|---|---|---|
| `_shared.py` | — | Common Ollama client + tool defs every pattern imports |
| `type1_reflex_agent.py` | Simple reflex | One tool call, no loop |
| `type2_react_agent.py` | ReAct | Multi-turn reason→act→observe loop |
| `type3_sequential_agent.py` | Sequential | Fixed A→B pipeline, no re-planning |
| `type4_parallel_agent.py` | Parallel fan-out/fan-in | Two calls genuinely run concurrently — timestamps prove overlap |
| `type5_hierarchical_agent.py` | Hierarchical multi-agent | Orchestrator delegates to specialist agents, assembles their outputs |
| `type6_reflective_agent.py` | Reflective / self-critique | Draft → critique → conditional revise |

## Run

```bash
pip install openai
export OLLAMA_BASE_URL=http://localhost:11434/v1   # or your ngrok tunnel + /v1
python type1_reflex_agent.py
# ...etc for each type
```

## Status
✅ Executed against a live `qwen3:8b` model via Ollama — all 6 patterns ran
end-to-end with zero code changes. Full captured output for each pattern
is in `RESULTS.md`. Note: `type6_reflective_agent.py` makes 3 sequential
model calls and took 2-4 minutes over the tunnel — budget accordingly if
you're running this live or in CI.
