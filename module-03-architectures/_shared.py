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
import datetime
from openai import OpenAI

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:8b")

client = OpenAI(base_url=BASE_URL, api_key="ollama")  # Ollama ignores the key, but the SDK requires one


def call_model(messages, tools=None):
    response = client.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    return response.choices[0].message


# ---------- Real tools, shared across every pattern ----------
def calculate(expression: str) -> str:
    return str(eval(expression, {"__builtins__": {}}, {}))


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
    import json

    args = json.loads(tool_call.function.arguments or "{}")
    return TOOL_IMPL[tool_call.function.name](**args)
