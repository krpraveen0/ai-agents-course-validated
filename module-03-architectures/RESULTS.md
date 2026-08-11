# Module 3 — Execution Results

All six architecture patterns executed against a live `qwen3:8b` model
served via Ollama, reached through an ngrok tunnel. No code changes were
required — every script ran as committed.

## Type 1 — Simple Reflex Agent
```
Question: What's 15% of $340?
Tool called: calculate({"expression":"340 * 0.15"})
Tool result: 51.0
```
One tool call, no loop, as advertised.

## Type 2 — ReAct Agent
```
Question: What time is it right now, and what's that hour multiplied by 60?

[Turn 1] Called get_current_time({}) -> 2026-08-11 14:24:32
[Turn 2] Model gave a final answer:
The current time is **14:24:32**.
The hour (14) multiplied by 60 is **840**.
```
Clean multi-turn reason → act → observe loop.

## Type 3 — Sequential Agent
```
Step A: Summarize the document
  -> Ollama is a lightweight runtime for running open-source LLMs locally...

Step B: Translate the summary to French
  -> Ollama est un runtime léger pour exécuter des modèles LLM open-source...

Pipeline complete. Step A's output fed directly into Step B -- no re-planning happened.
```
Fixed A→B pipeline confirmed, no re-planning branch taken.

## Type 4 — Parallel Fan-out/Fan-in Agent
```
Draft: The Eiffel Tower was built in 1887 and is located in Berlin, Germany.

Fact-check started 14:25:01.249460, finished 14:25:07.527110
  -> corrected to 1889, Paris, France

Tone-check started 14:25:01.252034, finished 14:25:11.957727
  -> flagged the same inaccuracy

Timestamps overlap (proof of real concurrency): True
```
Genuine concurrency confirmed via overlapping start/finish timestamps —
the model also correctly caught the deliberately-planted factual error in
both branches.

## Type 5 — Hierarchical Multi-Agent
```
Orchestrator delegating on topic: why local LLM agents matter for
privacy-sensitive use cases

-> Research agent: 3 supporting points (on-device processing, encryption, GDPR)
-> Structure agent: turned research into a 3-point outline
-> Composer agent: assembled outline into a cohesive final paragraph
```
Delegation → specialist output → assembly chain worked end to end.

## Type 6 — Reflective / Self-Critique Agent
```
Step 1: Draft       -> iterative Fibonacci function (no input validation)
Step 2: Critique     -> flagged missing validation for n < 0 / non-int input
Step 3: Revise       -> added isinstance + n < 0 check per the critique
```
Draft → critique → conditional revise loop confirmed; the revision
genuinely incorporated the critique's specific feedback rather than
regenerating from scratch.

**Note on timing:** this pattern makes 3 sequential model calls on an 8B
model over a tunnel and can take 2–4 minutes end to end. If you're
scripting CI or a live demo around it, budget accordingly (a 120s timeout
was too tight in testing; 240s was comfortable).

---

All six scripts ran with zero code changes from what's committed in this
folder. `_shared.py`'s `OLLAMA_BASE_URL` / `OLLAMA_MODEL` env-var pattern
worked as documented.
