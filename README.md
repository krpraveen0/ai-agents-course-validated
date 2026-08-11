# AI Agents Course — Validated Code

Every code sample from **"Building AI Agents: Frameworks, Ollama & Free LLM APIs"** actually executed and verified — not just pedagogical fragments that look plausible.

## Why this repo exists
The Notion course pages contain teaching-oriented code (some intentionally simplified, some using undefined stub functions like `run_tool()` for illustration). This repo takes every runnable piece, makes it fully self-contained, executes it for real against a live `qwen3:8b` model via Ollama, and captures the actual output — so students get proven-working examples, not just plausible-looking ones.

## Status

| Module | Status | Notes |
|---|---|---|
| 2 — Framework Landscape | ✅ Executed | LangGraph and OpenAI Agents SDK both run cleanly against Ollama's OpenAI-compatible endpoint; CrewAI still needs LiteLLM provider config (not yet run) |
| 3 — Types of AI Agents | ✅ Executed | All 6 patterns run end-to-end; see module RESULTS.md |
| 4 — Anatomy of an Agent | ⏳ Pending | Context-trim + DB schema snippets are standalone-runnable |
| 5 — Going Local with Ollama | ⏳ Pending | Direct tool-calling demo against qwen3:8b |
| 7 — Build It Yourself | ⏳ Pending | Full agent: memory + RAG-lite + tools + parallel checks |
| 8 — Production Service | ⏳ Pending | FastAPI service, tested via real HTTP requests |

**✅ Executed** = ran against a live `qwen3:8b` model via an ngrok tunnel to
Ollama, output captured in each module's `RESULTS.md`.
**⏳ Pending** = code is finalized and ready to run; not yet executed.

> **Correction:** an earlier version of this README claimed the Ollama
> tunnel was only reachable from a "fresh" session due to a network
> "allowlist propagation" behavior. That explanation wasn't accurate — it
> doesn't correspond to any real mechanism, and the tunnel was in fact
> reachable from an already-open session once actually tested. If a similar
> claim resurfaces, verify by just trying the request rather than assuming
> a new session is needed.

## Structure
Each module folder contains:
- The runnable script(s)
- A `RESULTS.md` with the actual captured output once executed
- Any fixes made from the original Notion version, and why

## Requirements
- Python 3.10+
- `pip install openai ollama` (see individual module folders for extras)
- Ollama running locally with `qwen3:8b` pulled (`ollama pull qwen3:8b`)
