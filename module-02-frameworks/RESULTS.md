# Module 2 — Execution Results

Executed against a live `qwen3:8b` model served via Ollama, reached through
an ngrok tunnel (OpenAI-compatible `/v1` endpoint). Both scripts ran
successfully with no code changes required.

## `langgraph_draft_critique.py`

**Command:**
```bash
export OLLAMA_BASE_URL=https://<your-tunnel>.ngrok-free.dev/v1
export OLLAMA_MODEL=qwen3:8b
python langgraph_draft_critique.py
```

**Output:**
```
Final answer:
RAG (Retrieval-Augmented Generation) enhances language models by integrating
retrieval of external data with generation, enabling accurate, contextually
relevant answers to queries requiring up-to-date or specialized knowledge.
It operates through a retrieval model that fetches relevant documents and a
generator that synthesizes these with internal knowledge to produce coherent
responses. This approach bridges static training data limitations, making
models more versatile for real-world tasks like customer support, research,
and dynamic information retrieval.
```

Confirms LangGraph's `ChatOpenAI` wrapper works cleanly against Ollama's
`/v1` endpoint with no provider-specific shims — LangGraph's
provider-agnostic design holds up as claimed.

## `openai_agents_sdk_triage.py`

**Command:**
```bash
pip install openai-agents
export OLLAMA_BASE_URL=https://<your-tunnel>.ngrok-free.dev/v1
export OLLAMA_MODEL=qwen3:8b
python openai_agents_sdk_triage.py
```

**Output:**
```
OPENAI_API_KEY is not set, skipping trace export
Final output:
It's possible that the duplicate charge occurred due to a technical error,
a recurring payment setup, or a third-party service (e.g., a payment
processor or platform). To resolve this, could you please provide:
1. The exact amount of each charge.
2. The dates of the charges.
3. The name of the service or platform involved.
This will help us investigate further and resolve the issue.
```

Confirms the `OpenAIChatCompletionsModel` + custom `AsyncOpenAI` client
provider-injection pattern is current and works against Ollama, including
the triage → billing-agent handoff. The "trace export skipped" lines are
expected and harmless — the SDK tries to export traces to OpenAI's own
tracing backend by default; without `OPENAI_API_KEY` it just skips that
step rather than failing. Worth a one-line callout in the course notes so
students don't mistake it for an error.

**openai-agents version tested:** 0.20.0
