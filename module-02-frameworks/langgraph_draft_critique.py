"""
Module 2 -- LangGraph example, wired to run against local Ollama instead of
a cloud model.

The Notion snippet uses a placeholder call_model() function. This version
uses LangGraph's actual ChatOpenAI-compatible wrapper pointed at Ollama's
OpenAI-compatible endpoint, so it's a real, runnable graph.

Install:
    pip install langgraph langchain-openai

Run:
    export OLLAMA_BASE_URL=http://localhost:11434/v1
    python langgraph_draft_critique.py
"""

import os
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI

BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:8b")

llm = ChatOpenAI(base_url=BASE_URL, api_key="ollama", model=MODEL)


class State(TypedDict):
    question: str
    answer: str


def draft(state: State) -> dict:
    response = llm.invoke(state["question"])
    return {"answer": response.content}


def critique(state: State) -> dict:
    response = llm.invoke(f"Improve this answer, keep it under 3 sentences: {state['answer']}")
    return {"answer": response.content}


graph = StateGraph(State)
graph.add_node("draft", draft)
graph.add_node("critique", critique)
graph.add_edge(START, "draft")
graph.add_edge("draft", "critique")
graph.add_edge("critique", END)

app = graph.compile()

if __name__ == "__main__":
    result = app.invoke({"question": "What is RAG?", "answer": ""})
    print("Final answer:")
    print(result["answer"])
