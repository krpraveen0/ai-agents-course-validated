"""
The committed demo only tests ONE path: a billing question that should
hand off. It never tests the negative case -- does a non-billing question
correctly get answered by the triage agent directly, without a bogus handoff?
"""
import os, asyncio, sys
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "qwen3:8b")

client = AsyncOpenAI(base_url=BASE_URL, api_key="ollama")
model = OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client)

billing_agent = Agent(name="Billing agent", instructions="Handle billing questions concisely.", model=model)
triage_agent = Agent(
    name="Triage agent",
    instructions="Route billing questions to the billing agent. Answer other questions yourself, briefly.",
    handoffs=[billing_agent],
    model=model,
)

results = []
def check(name, cond, detail=""):
    status = "PASS" if cond else "FAIL"
    results.append(status)
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))

async def main():
    # Case 1 (already proven): billing question SHOULD hand off
    r1 = await Runner.run(triage_agent, "Why was I charged twice this month?")
    handed_off_1 = any(getattr(item, "agent", None) and item.agent.name == "Billing agent" for item in r1.new_items) if hasattr(r1, "new_items") else None
    # last_agent is the more reliable signal across SDK versions
    ended_on_billing = getattr(r1, "last_agent", None) is not None and r1.last_agent.name == "Billing agent"
    check("billing question hands off to Billing agent", ended_on_billing, f"last_agent={getattr(r1,'last_agent',None) and r1.last_agent.name}")

    # Case 2 (NOT in the original demo): non-billing question should NOT hand off
    r2 = await Runner.run(triage_agent, "What's the capital of Japan?")
    stayed_on_triage = getattr(r2, "last_agent", None) is not None and r2.last_agent.name == "Triage agent"
    mentions_tokyo = "tokyo" in r2.final_output.lower()
    check("non-billing question is answered directly (no handoff)", stayed_on_triage, f"last_agent={r2.last_agent.name}")
    check("non-billing answer is actually correct", mentions_tokyo, f"output: {r2.final_output[:150]}")

    passed = results.count("PASS")
    print(f"\n{passed} passed, {len(results)-passed} failed out of {len(results)} checks")
    sys.exit(1 if passed < len(results) else 0)

asyncio.run(main())
