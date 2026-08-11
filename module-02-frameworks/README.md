# Module 2 — The Framework Landscape (validated code)

The Notion module's snippets use placeholder/cloud model calls to keep the
focus on each framework's orchestration style. This folder makes them
actually runnable against your local Ollama instance.

## Files

| File | Framework | Notes |
|---|---|---|
| `langgraph_draft_critique.py` | LangGraph | Uses `langchain-openai`'s `ChatOpenAI` pointed at Ollama's `/v1` endpoint — works cleanly, LangGraph is provider-agnostic by design |
| `openai_agents_sdk_triage.py` | OpenAI Agents SDK | Uses `OpenAIChatCompletionsModel` + a custom `AsyncOpenAI` client to redirect at Ollama — this is the documented workaround since the SDK defaults to OpenAI's own endpoint |
| `crewai_notes.md` | CrewAI | Not included as a runnable script here — see notes below |

## CrewAI — why it's handled differently

CrewAI's default LLM wiring goes through LiteLLM, which needs an
`ollama/<model>` style model string rather than a base_url override, e.g.:

```python
from crewai import Agent
researcher = Agent(role="Researcher", goal="...", backstory="...",
                    llm="ollama/qwen3:8b")
```

This also pulls in a heavier dependency tree (`crewai`, `litellm`, and their
transitive deps) than the other two frameworks. Given that, it's flagged as
lower priority to fully validate here unless you want the install — happy to
do it, just wanted to call out the extra weight before pulling it in.

## Run

```bash
pip install langgraph langchain-openai openai-agents
export OLLAMA_BASE_URL=http://localhost:11434/v1
python langgraph_draft_critique.py
python openai_agents_sdk_triage.py
```

## Status
✅ Executed against a live `qwen3:8b` model via Ollama (see `RESULTS.md`).
Both scripts ran with zero code changes. `openai_agents_sdk_triage.py`'s
provider-injection pattern (`OpenAIChatCompletionsModel` + custom
`AsyncOpenAI` client) was confirmed working with `openai-agents==0.20.0` —
worth re-checking if you're on a much newer SDK version, since that's
still the part most likely to drift.
