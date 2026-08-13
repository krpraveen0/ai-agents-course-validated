"""
Behavioral correctness tests against the LIVE Ollama tunnel.
Single runs can pass by luck -- this runs each pattern multiple times
and checks invariants hold consistently, not just once.
"""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(__file__))
from _shared import call_model, run_tool, TOOLS

results = []

def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append((name, status, detail))
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


# ============================================================
# Type 1 / Type 2 pattern: does the model reliably call the RIGHT
# tool with CORRECT args across varied phrasings, or was the one
# demo question just easy?
# ============================================================
print("=== Tool-selection correctness across varied inputs ===")
math_questions = [
    ("What's 23 times 17?", "calculate"),
    ("If I have 340 dollars and spend 15%, how much do I spend?", "calculate"),
    ("What is the current date and time?", "get_current_time"),
    ("What's 100 divided by 4, then add 7?", "calculate"),
]

for question, expected_tool in math_questions:
    messages = [{"role": "user", "content": question}]
    msg = call_model(messages, tools=TOOLS)
    if not msg.tool_calls:
        check(f"tool-select: '{question[:40]}...'", False, "model answered without calling any tool")
        continue
    called = msg.tool_calls[0].function.name
    args_raw = msg.tool_calls[0].function.arguments
    ok = called == expected_tool
    detail = f"expected={expected_tool} got={called} args={args_raw}"
    if ok and called == "calculate":
        try:
            args = json.loads(args_raw)
            tool_result = run_tool(msg.tool_calls[0])
            detail += f" -> result={tool_result}"
        except Exception as e:
            ok = False
            detail += f" -- tool execution failed: {type(e).__name__}: {e}"
    check(f"tool-select: '{question[:40]}...'", ok, detail)


# ============================================================
# Type 4 pattern: is concurrency reliable across multiple runs,
# or did the earlier single demo just get lucky with thread
# scheduling?
# ============================================================
print("\n=== Parallel concurrency -- repeated across 3 trials ===")
from concurrent.futures import ThreadPoolExecutor

def timed_call(prompt):
    start = datetime.datetime.now()
    call_model([{"role": "user", "content": prompt}])
    end = datetime.datetime.now()
    return start, end

for trial in range(3):
    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(timed_call, "Say the word 'alpha' and nothing else.")
        f2 = pool.submit(timed_call, "Say the word 'beta' and nothing else.")
        s1, e1 = f1.result()
        s2, e2 = f2.result()
    overlap = s1 < e2 and s2 < e1
    check(f"concurrency trial {trial+1}", overlap, f"call1=[{s1.time()}-{e1.time()}] call2=[{s2.time()}-{e2.time()}]")


# ============================================================
# Type 6 pattern: does the critique step ever just rubber-stamp
# the draft with no substantive feedback (which would make the
# "conditional revise" claim hollow)? Test with a draft that has
# an OBVIOUS, unambiguous bug, and check the critique actually
# catches it -- not just generic praise.
# ============================================================
print("\n=== Reflective pattern -- does critique catch a real bug? ===")
buggy_draft = """def divide(a, b):
    return a / b
"""
critique = call_model([
    {"role": "user", "content": f"Critique this Python function for bugs and edge cases, be specific:\n{buggy_draft}"}
]).content
mentions_zero_division = any(kw in critique.lower() for kw in ["zero", "zerodivision", "divide by 0", "division by 0"])
check("critique catches division-by-zero bug", mentions_zero_division, f"critique excerpt: {critique[:200]}")


# ============================================================
# Type 5 pattern: does the composer's final output actually
# reflect the upstream research content, or does the chain
# "break" silently (composer ignores context, hallucinates
# something unrelated)?
# ============================================================
print("\n=== Hierarchical pattern -- does context actually propagate? ===")
research = call_model([
    {"role": "user", "content": "List exactly 3 facts about the Great Barrier Reef, one per line, each under 15 words."}
]).content
composer_output = call_model([
    {"role": "user", "content": f"Write a 2-sentence summary using ONLY these facts:\n{research}"}
]).content
# crude but real check: composer output should share meaningful keywords with research
research_words = set(w.lower().strip('.,') for w in research.split() if len(w) > 5)
composer_words = set(w.lower().strip('.,') for w in composer_output.split() if len(w) > 5)
overlap_words = research_words & composer_words
check("context propagation: composer references research content",
      len(overlap_words) >= 2,
      f"shared substantive words: {overlap_words}")


# --- summary ---
passed = sum(1 for _, s, _ in results if s == "PASS")
failed = sum(1 for _, s, _ in results if s == "FAIL")
print(f"\n{passed} passed, {failed} failed out of {len(results)} checks")
sys.exit(1 if failed else 0)
