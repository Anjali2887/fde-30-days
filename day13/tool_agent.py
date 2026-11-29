"""Chapter 5: the tool-calling loop. The model asks, your code decides and runs, the result goes back.
Run:  python tool_agent.py   (you are logged in as customer C1001; an empty line quits)
"""
import json

import requests

from bank_tools import TOOLS, run_tool
from llm_config import MODEL, OPTIONS

CHAT_URL = "http://localhost:11434/api/chat"
MAX_STEPS = 4  # a hard stop, so a confused model can never loop forever

SYSTEM = (
    "You are a support assistant for Example Bank. The customer is already logged in. "
    "Use a tool when you need account data or need to act. Never invent balances, transactions "
    "or card numbers. If no tool fits, say what you cannot do. Keep answers short and polite."
    "Only call a tool when the customer asks for their own account data or an action. If the request is unclear or missing required details, ask a question instead."
)


def call_model(messages: list[dict]) -> dict:
    resp = requests.post(
        CHAT_URL,
        json={"model": MODEL, "messages": messages, "tools": TOOLS, "stream": False,
              "options": {**OPTIONS, "temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 300}},
        timeout=600,
    )
    data = resp.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data["message"]


def ask_customer(question: str) -> bool:
    return input(f"  [confirm] {question} (yes/no): ").strip().lower() == "yes"


def answer(customer_id: str, question: str, confirm=ask_customer) -> tuple[str, list[dict]]:
    """Returns the final answer and the list of tool calls that were requested."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    requested = []
    for _ in range(MAX_STEPS):
        message = call_model(messages)
        messages.append(message)
        tool_calls = message.get("tool_calls") or []
        if not tool_calls:
            return message.get("content", ""), requested
        for call in tool_calls:
            name = call["function"]["name"]
            arguments = call["function"].get("arguments") or {}
            result = run_tool(customer_id, name, arguments, confirm)
            requested.append({"tool": name, "arguments": arguments, "result": result})
            messages.append({"role": "tool", "tool_name": name, "content": json.dumps(result)})
    return "Sorry, I could not complete that. Please contact our helpline.", requested


if __name__ == "__main__":
    print("Example Bank assistant. You are logged in as customer C1001. Empty line to quit.")
    while True:
        question = input("\nYou: ").strip()
        if not question:
            break
        reply, requested = answer("C1001", question)
        for call in requested:
            print(f"  [tool] {call['tool']} {call['arguments']} -> {call['result']}")
        print("Assistant:", reply)
