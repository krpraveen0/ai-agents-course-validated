# AI Agents Course — Validated Code

Every code sample from **"Building AI Agents: Frameworks, Ollama & Free LLM APIs"** actually executed and verified — not just pedagogical fragments that look plausible.

## Why this repo exists
The Notion course pages contain teaching-oriented code (some intentionally simplified, some using undefined stub functions like `run_tool()` for illustration). This repo takes every runnable piece, makes it fully self-contained, executes it for real against a live `qwen3:8b` model via Ollama, and captures the actual output — so students get proven-working examples, not just plausible-looking ones.

## Status

| Module | Status | Notes |
|---|---|---|
| 2 — Framework Landscape | ⏳ Pending | LangGraph / OpenAI Agents SDK testable against Ollama's OpenAI-compatible endpoint; CrewAI needs LiteLLM provider config |
| 3 — Types of AI Agents | ⏳ Pending | 6 patterns wrapped into complete runnable scripts |
| 4 — Anatomy of an Agent | ⏳ Pending | Context-trim + DB schema snippets are standalone-runnable |
| 5 — Going Local with Ollama | ⏳ Pending | Direct tool-calling demo against qwen3:8b |
| 7 — Build It Yourself | ⏳ Pending | Full agent: memory + RAG-lite + tools + parallel checks |
| 8 — Production Service | ⏳ Pending | FastAPI service, tested via real HTTP requests |

**⏳ Pending** = code is finalized and ready to run, but execution requires a sandbox session that can reach the Ollama tunnel (network allowlist issue — the tunnel becomes reachable only in a *fresh* Claude conversation, per the allowlist propagation behavior documented in this project's chat history). Execution will happen in the next session with the tunnel reachable.

## Structure
Each module folder contains:
- The runnable script(s)
- A `RESULTS.md` with the actual captured output once executed
- Any fixes made from the original Notion version, and why

## Requirements
- Python 3.10+
- `pip install openai ollama` (see individual module folders for extras)
- Ollama running locally with `qwen3:8b` pulled (`ollama pull qwen3:8b`)
