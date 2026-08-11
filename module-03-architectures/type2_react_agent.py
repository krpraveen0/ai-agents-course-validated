"""
Type 2 -- ReAct Agent (Reason + Act)

The model alternates between thinking and acting, observing each result
before deciding the next step. Runs for multiple turns until it decides
it's done -- unlike Type 1, which stops after one tool call.

Run:
    python type2_react_agent.py
"""

from _shared import call_model, run_tool, TOOLS

QUESTION = "What time is it right now, and what's that hour multiplied by 60?"
MAX_TURNS = 5


def main():
    messages = [{"role": "user", "content": QUESTION}]
    print(f"Question: {QUESTION}\n")

    for turn in range(MAX_TURNS):
        message = call_model(messages, tools=TOOLS)

        if not message.tool_calls:
            print(f"[Turn {turn + 1}] Model gave a final answer:")
            print(message.content)
            return

        messages.append(message.model_dump(exclude_unset=True))
        for call in message.tool_calls:
            result = run_tool(call)
            print(f"[Turn {turn + 1}] Called {call.function.name}({call.function.arguments}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})

    print("(hit MAX_TURNS without a final answer)")


if __name__ == "__main__":
    main()
