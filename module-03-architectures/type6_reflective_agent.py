"""
Type 6 -- Reflective / Self-Critique Agent

After producing a draft, the agent reviews its own output against
criteria and revises before returning a final answer. Good for anything
where correctness matters more than speed.

Run:
    python type6_reflective_agent.py
"""

from _shared import call_model

TASK = "Write a Python function that returns the nth Fibonacci number."


def main():
    print(f"Task: {TASK}\n")

    print("Step 1: Draft")
    draft = call_model([{"role": "user", "content": TASK}]).content
    print(draft + "\n")

    print("Step 2: Critique")
    critique = call_model(
        [{"role": "user", "content": f"Review this code for bugs and edge cases:\n{draft}"}]
    ).content
    print(critique + "\n")

    if "looks good" in critique.lower() or "no bugs" in critique.lower() or "no issues" in critique.lower():
        print("Critique found no real issues -- returning draft unchanged.")
        final = draft
    else:
        print("Step 3: Revise using the critique")
        final = call_model(
            [{"role": "user", "content": f"Revise this code using the feedback:\n\nOriginal:\n{draft}\n\nFeedback:\n{critique}"}]
        ).content
        print(final)


if __name__ == "__main__":
    main()
