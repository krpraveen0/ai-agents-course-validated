"""
Shared config + tool definitions for all six Module 3 architecture demos.

Every script in this folder imports from here so the "shape" of the
architecture is the only thing that differs between files -- exactly the
point Module 3 makes (the shape IS the architecture).

Usage:
    export OLLAMA_BASE_URL=http://localhost:11434/v1   # or your ngrok URL + /v1
    python reflex_agent.py
"""

import os
import ast
import operator
import datetime
from openai import OpenAI

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:8b")

client = OpenAI(base_url=BASE_URL, api_key="ollama")  # Ollama ignores the key, but the SDK requires one


def call_model(messages, tools=None):
    response = client.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    return response.choices[0].message


# ---------- Real tools, shared across every pattern ----------

# calculate() used to be `eval(expression, {"__builtins__": {}}, {})`. That
# blocks `__import__` but NOT attribute-chain sandbox escapes -- e.g.
# `().__class__.__bases__[0].__subclasses__()` walks the live class
# hierarchy and returns every loaded class, a real stepping stone toward
# code execution. `__builtins__`-restricted eval() is a well-known leaky
# sandbox, not a safe one. This version instead parses the expression into
# an AST and only evaluates a fixed whitelist of arithmetic node types --
# there's no way to reach an attribute, a name, a call, or a subscript, so
# there's no chain to walk.
_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _safe_eval_node(node):
    if isinstance(node, ast.Expression):
        return _safe_eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"unsupported constant: {node.value!r}")
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        return _ALLOWED_BINOPS[type(node.op)](_safe_eval_node(node.left), _safe_eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        return _ALLOWED_UNARYOPS[type(node.op)](_safe_eval_node(node.operand))
    raise ValueError(f"disallowed expression element: {type(node).__name__}")


def calculate(expression: str) -> str:
    if not expression or not expression.strip():
        raise ValueError("calculate() requires a non-empty expression")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"invalid expression syntax: {e}") from e
    return str(_safe_eval_node(tree))


def get_current_time() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a simple arithmetic expression",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]

TOOL_IMPL = {"calculate": calculate, "get_current_time": get_current_time}


def run_tool(tool_call):
    """
    Dispatches a model-issued tool call to its implementation.

    Local 8B-class models occasionally emit a tool call with `arguments`
    that is None, empty, or missing a required key -- this isn't
    hypothetical, it happens on real malformed generations. The old
    version did `json.loads(tool_call.function.arguments or "{}")` and
    then called the tool with **args, which crashed with an uncaught
    TypeError the moment a required key was missing (e.g. calculate()
    called with no "expression"). That crashes the whole script instead
    of letting the agent loop see the failure and recover, which is what
    every one of these architecture patterns is supposed to demonstrate.

    Now: bad tool names, bad JSON, and missing required arguments all
    return a descriptive error string instead of raising -- the calling
    script can feed that back to the model as a tool result and let the
    ReAct-style loop actually react to it, same as a real production
    agent has to.
    """
    import json

    name = tool_call.function.name
    if name not in TOOL_IMPL:
        return f"Error: unknown tool '{name}'"

    raw_args = tool_call.function.arguments
    try:
        args = json.loads(raw_args) if raw_args else {}
    except (json.JSONDecodeError, TypeError) as e:
        return f"Error: could not parse arguments for '{name}': {e}"

    try:
        return TOOL_IMPL[name](**args)
    except TypeError as e:
        return f"Error: '{name}' called with invalid/missing arguments {args!r}: {e}"
    except Exception as e:
        return f"Error: '{name}' raised {type(e).__name__}: {e}"
