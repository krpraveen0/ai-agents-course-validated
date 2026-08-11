"""
Type 1 -- Simple Reflex / Single-Shot Tool Agent

One user input -> model decides on zero or one tool call -> tool runs -> model
answers. No loop, no memory beyond the current turn.

Run:
    python type1_reflex_agent.py
"""

from _shared import call_model, run_tool, TOOLS

QUESTION = "What's 15% of $340?"


def main():
    messages = [{"role": "user", "content": QUESTION}]
    message = call_model(messages, tools=TOOLS)

    if message.tool_calls:
        # One decision, then done -- no loop back to the model for a second round
        call = message.tool_calls[0]
        result = run_tool(call)
        print(f"Question: {QUESTION}")
        print(f"Tool called: {call.function.name}({call.function.arguments})")
        print(f"Tool result: {result}")
    else:
        print(f"Question: {QUESTION}")
        print(f"Direct answer (no tool needed): {message.content}")


if __name__ == "__main__":
    main()
