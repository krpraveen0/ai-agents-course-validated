"""
Type 5 -- Hierarchical / Multi-Agent ("agents of agents")

An orchestrator breaks the task into sub-tasks and delegates each to a
specialist agent, then assembles their outputs. Each specialist gets a
narrower, more focused prompt than one generalist agent could hold at once.

Run:
    python type5_hierarchical_agent.py
"""

from _shared import call_model

TOPIC = "why local LLM agents matter for privacy-sensitive use cases"


def run_agent(role_prompt, input_text):
    return call_model([{"role": "user", "content": f"{role_prompt}\n\nInput:\n{input_text}"}]).content


def main():
    print(f"Orchestrator delegating on topic: {TOPIC}\n")

    print("-> Research agent")
    research = run_agent(
        "You are a research agent. List 3 concrete facts relevant to this topic, one per line.", TOPIC
    )
    print(research + "\n")

    print("-> Structure agent (runs on research agent's output)")
    structure = run_agent(
        "You are a structure agent. Turn these facts into a 3-point outline for a short article.", research
    )
    print(structure + "\n")

    print("-> Composer agent (assembles everything)")
    final = run_agent(
        "You are a composer agent. Write a tight 3-sentence summary using this outline.", structure
    )
    print(final)


if __name__ == "__main__":
    main()
