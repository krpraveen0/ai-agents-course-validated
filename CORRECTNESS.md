# Correctness Audit — Modules 2 & 3

This goes beyond "the scripts ran without crashing" (see each module's
`RESULTS.md` for that). This is a real correctness pass: deterministic
unit tests for the pure-Python parts, and multi-trial behavioral tests
for the model-dependent parts, since a single demo run can pass by luck.

**Result: 2 real bugs found and fixed. 33/33 checks pass after the fix,
with zero regressions to the original demo behavior.**

## Bugs found (both in `module-03-architectures/_shared.py`)

### 1. `calculate()` had a real sandbox escape

The old implementation was:
```python
def calculate(expression: str) -> str:
    return str(eval(expression, {"__builtins__": {}}, {}))
```

Blocking `__builtins__` stops direct calls like `__import__(...)`, but it
does **not** stop attribute-chain escapes. This input:
```python
calculate("().__class__.__bases__[0].__subclasses__()")
```
returned the full list of every loaded Python class — a well-known,
documented way to walk from a restricted `eval()` back to something
exploitable. This is not a hypothetical; it's a standard technique.

**Fix:** replaced `eval()` with an AST-based whitelist evaluator. The
expression is parsed with `ast.parse(..., mode="eval")` and only
`Constant`, `BinOp` (+, -, *, /, //, %, **), and `UnaryOp` (+, -) nodes
are evaluated. There is no `Name`, `Attribute`, `Call`, or `Subscript`
node in the whitelist, so there's no way to construct an attribute chain
at all — not "blocked by a check," structurally impossible to express.

Regression test confirms the exact previously-working escape now raises
`ValueError` instead of returning data.

### 2. `run_tool()` crashed on malformed tool-call arguments

The old implementation was:
```python
def run_tool(tool_call):
    args = json.loads(tool_call.function.arguments or "{}")
    return TOOL_IMPL[tool_call.function.name](**args)
```

If `arguments` was `None` (which local 8B-class models occasionally emit
on malformed generations — not common, but real), this produced an
uncaught `TypeError` when `calculate()` was called with no `expression`
kwarg, crashing the entire script. Same problem for an unknown tool name
(uncaught `KeyError`) or malformed JSON (uncaught `JSONDecodeError`).

**Fix:** `run_tool()` now catches all three failure modes and returns a
descriptive `"Error: ..."` string instead of raising. This matters
specifically because these scripts exist to *teach* agent patterns —
several of them (ReAct, reflective) are built around the idea of the loop
observing a result and reacting to it. A tool that just crashes the
process defeats that; a tool that returns "Error: ..." lets the pattern
work as designed even when the model misbehaves.

## What was tested and how

### Deterministic tests — `module-03-architectures/test_tools_correctness.py`
Pure Python, no model calls, 100% reproducible. 21 checks: correct
arithmetic across operator types, both confirmed security escapes (now
blocked), `get_current_time()` format and freshness, and `run_tool()`
dispatch/error-handling for all the failure modes above.

### Behavioral tests — `module-03-architectures/test_behavioral_correctness.py`
Runs against the live Ollama tunnel, multiple trials per pattern since a
single run proves nothing about consistency:
- **Tool selection** tested across 4 differently-phrased questions (not
  just the one scripted demo) — model correctly picked `calculate` vs.
  `get_current_time` and produced valid arguments every time.
- **Parallel concurrency** re-verified across 3 independent trials via
  overlapping start/end timestamps, not a one-off scheduling fluke.
- **Reflective critique** tested against a draft with an unambiguous,
  deliberately planted bug (no zero-check in a `divide()` function) —
  confirmed the critique step names the actual bug rather than giving
  generic praise.
- **Hierarchical context propagation** tested by checking the composer
  agent's final output shares substantive vocabulary with the research
  agent's output — confirms content is genuinely passed forward through
  the chain, not each stage hallucinating independently.

### Handoff logic tests — `module-02-frameworks/test_handoff_correctness.py`
The original demo only proved the *positive* case (a billing question
hands off to the billing agent). Added the *negative* case: a non-billing
question ("What's the capital of Japan?") correctly stays on the triage
agent and is answered directly and correctly — no bogus handoff.

## What this audit did NOT cover

- Modules 4, 5, 7, 8 — untouched, still genuinely pending.
- Adversarial/fuzzing beyond the specific attack vectors tested (e.g. no
  systematic fuzzing of the AST evaluator, no network-failure injection
  mid-call).
- Output *quality* grading beyond structural/keyword checks — e.g. no
  independent verification that the French translation in `type3` is
  fluent, or that Module 2's RAG explanation is pedagogically ideal.
  These are correctness/robustness checks, not content quality review.

## Full results

```
module-03-architectures/test_tools_correctness.py:       21 passed, 0 failed
module-03-architectures/test_behavioral_correctness.py:   9 passed, 0 failed
module-02-frameworks/test_handoff_correctness.py:          3 passed, 0 failed
--------------------------------------------------------------------
Total:                                                    33 passed, 0 failed
```

All six Module 3 demo scripts and both Module 2 scripts were re-run
end-to-end after the `_shared.py` fix to confirm zero behavioral
regressions — output is materially identical to the pre-fix runs
recorded in each module's `RESULTS.md`.
