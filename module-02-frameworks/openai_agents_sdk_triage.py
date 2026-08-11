"""
Module 2 -- OpenAI Agents SDK example, wired to run against local Ollama.

The SDK is built around OpenAI's client by default. To point it at Ollama's
OpenAI-compatible endpoint, we inject a custom AsyncOpenAI client and use
OpenAIChatCompletionsModel -- the SDK's documented pattern for non-OpenAI
providers. Verify this against the current SDK docs before relying on it;
the exact provider-injection API has moved before and may move again.

Install:
    pip install openai-agents

Run:
    export OLLAMA_BASE_URL=http://localhost:11434/v1
    python openai_agents_sdk_triage.py
"""

import os
import asyncio
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "qwen3:8b")

client = AsyncOpenAI(base_url=BASE_URL, api_key="ollama")
model = OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client)

billing_agent = Agent(
    name="Billing agent",
    instructions="Handle billing questions concisely.",
    model=model,
)

triage_agent = Agent(
    name="Triage agent",
    instructions="Route billing questions to the billing agent. Answer other questions yourself, briefly.",
    handoffs=[billing_agent],
    model=model,
)


async def main():
    result = await Runner.run(triage_agent, "Why was I charged twice this month?")
    print("Final output:")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
