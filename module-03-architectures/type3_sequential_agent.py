"""
Type 3 -- Sequential / Pipeline Agent

A fixed chain: Step A's output becomes Step B's input. No re-planning --
the structure is decided by the developer, not the model. Cheaper and
more reliable than ReAct because the plan is baked in, not re-derived
every turn.

Run:
    python type3_sequential_agent.py
"""

from _shared import call_model

DOCUMENT = (
    "Ollama is a lightweight runtime for running open-source LLMs locally. "
    "It pulls a model with one command and serves it over a local API, "
    "with no manual CUDA setup or Python environment wrangling required."
)


def main():
    print("Step A: Summarize the document")
    draft = call_model([{"role": "user", "content": f"Summarize this document in one sentence:\n{DOCUMENT}"}]).content
    print(f"  -> {draft}\n")

    print("Step B: Translate the summary to French")
    translated = call_model([{"role": "user", "content": f"Translate to French:\n{draft}"}]).content
    print(f"  -> {translated}\n")

    print("Pipeline complete. Step A's output fed directly into Step B -- no re-planning happened.")


if __name__ == "__main__":
    main()
