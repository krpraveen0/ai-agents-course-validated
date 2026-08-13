"""
Deterministic correctness tests for _shared.py's tool implementations.
No model calls -- these are pure Python and should be 100% reproducible.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from _shared import calculate, get_current_time, run_tool, TOOL_IMPL
import datetime
import json
from types import SimpleNamespace

results = []

def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    results.append((name, status, detail))
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


# --- calculate() correctness ---
check("calculate: basic arithmetic", calculate("2 + 2") == "4")
check("calculate: matches type1's real usage", calculate("340 * 0.15") == "51.0")
check("calculate: operator precedence", calculate("2 + 3 * 4") == "14")
check("calculate: parentheses", calculate("(2 + 3) * 4") == "20")
check("calculate: negative numbers", calculate("-5 + 3") == "-2")
check("calculate: float division", calculate("10 / 4") == "2.5")

# --- calculate() edge cases / robustness ---
try:
    calculate("1 / 0")
    check("calculate: division by zero", False, "did not raise")
except ZeroDivisionError:
    check("calculate: division by zero", True, "raises ZeroDivisionError -- run_tool() now catches this and returns an error string instead of crashing the caller")
except Exception as e:
    check("calculate: division by zero", False, f"raised unexpected {type(e).__name__}: {e}")

try:
    calculate("")
    check("calculate: empty string", False, "did not raise")
except ValueError:
    check("calculate: empty string", True, "raises ValueError with a clear message, not a bare SyntaxError")
except Exception as e:
    check("calculate: empty string", False, f"raised unexpected {type(e).__name__}: {e}")

# security: calculate() now uses an AST whitelist, not eval(). Confirm both
# previously-successful and previously-failed attack vectors are blocked.
try:
    result = calculate("__import__('os').system('echo pwned')")
    check("calculate: blocks __import__ injection", False, f"SECURITY ISSUE -- returned {result!r} instead of raising")
except ValueError:
    check("calculate: blocks __import__ injection", True, "ValueError -- Call/Name nodes aren't in the AST whitelist")
except Exception as e:
    check("calculate: blocks __import__ injection", False, f"raised unexpected {type(e).__name__}: {e}")

try:
    # this one previously WORKED (the confirmed sandbox escape) -- must now be blocked
    result = calculate("().__class__.__bases__[0].__subclasses__()")
    check("calculate: blocks class-hierarchy escape (regression test for the fixed bug)", False,
          f"STILL VULNERABLE -- returned data instead of raising: {str(result)[:100]}")
except ValueError:
    check("calculate: blocks class-hierarchy escape (regression test for the fixed bug)", True,
          "ValueError -- Attribute/Subscript/Call/Tuple nodes aren't in the AST whitelist, so this chain can't be built at all now")
except Exception as e:
    check("calculate: blocks class-hierarchy escape (regression test for the fixed bug)", False, f"raised unexpected {type(e).__name__}: {e}")

# make sure the fix didn't break legitimate expressions with unary minus / mixed ops
check("calculate: still handles unary minus after fix", calculate("-5 + -3") == "-8")
check("calculate: still handles nested parens after fix", calculate("((2 + 3) * (4 - 1))") == "15")
check("calculate: still handles modulo and power after fix", calculate("2 ** 10 % 7") == "2")

# --- get_current_time() correctness ---
t = get_current_time()
try:
    parsed = datetime.datetime.strptime(t, "%Y-%m-%d %H:%M:%S")
    now = datetime.datetime.now()
    delta = abs((now - parsed).total_seconds())
    check("get_current_time: format matches %Y-%m-%d %H:%M:%S", True)
    check("get_current_time: value is actually current (within 5s)", delta < 5, f"delta={delta:.2f}s")
except ValueError as e:
    check("get_current_time: format matches %Y-%m-%d %H:%M:%S", False, str(e))

# --- run_tool() dispatch correctness ---
fake_call = SimpleNamespace(
    function=SimpleNamespace(name="calculate", arguments=json.dumps({"expression": "6 * 7"}))
)
check("run_tool: dispatches to calculate correctly", run_tool(fake_call) == "42")

fake_call2 = SimpleNamespace(
    function=SimpleNamespace(name="get_current_time", arguments="{}")
)
check("run_tool: dispatches to get_current_time correctly", isinstance(run_tool(fake_call2), str))

fake_call_bad_args = SimpleNamespace(
    function=SimpleNamespace(name="calculate", arguments=None)
)
result = run_tool(fake_call_bad_args)
check("run_tool: handles arguments=None gracefully (regression test for the fixed bug)",
      isinstance(result, str) and result.startswith("Error:"),
      f"got: {result!r} -- no longer crashes the whole script, returns a string the agent loop can react to")

fake_call_unknown_tool = SimpleNamespace(
    function=SimpleNamespace(name="delete_database", arguments="{}")
)
result = run_tool(fake_call_unknown_tool)
check("run_tool: rejects unknown tool name with a clear error, no crash",
      isinstance(result, str) and "unknown tool" in result,
      f"got: {result!r}")

fake_call_bad_json = SimpleNamespace(
    function=SimpleNamespace(name="calculate", arguments="{not valid json")
)
result = run_tool(fake_call_bad_json)
check("run_tool: handles malformed JSON arguments gracefully",
      isinstance(result, str) and result.startswith("Error:"),
      f"got: {result!r}")

fake_call_div_zero = SimpleNamespace(
    function=SimpleNamespace(name="calculate", arguments=json.dumps({"expression": "1/0"}))
)
result = run_tool(fake_call_div_zero)
check("run_tool: handles division-by-zero gracefully (was an uncaught crash before)",
      isinstance(result, str) and result.startswith("Error:"),
      f"got: {result!r}")

# --- summary ---
passed = sum(1 for _, s, _ in results if s == "PASS")
failed = sum(1 for _, s, _ in results if s == "FAIL")
print(f"\n{passed} passed, {failed} failed out of {len(results)} checks")
sys.exit(1 if failed else 0)
