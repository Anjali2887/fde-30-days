"""Chapter 6: the same "card misuse" job as a WORKFLOW: your code fixes the steps, the model only writes.
Compare with agent.py: fewer model calls, the same steps every time, easier to test and approve.
Run:  python workflow.py
"""
import json

import requests

from agent_tools import PolicySearchArgs, policy_search
from bank_tools import RecentTransactionsArgs, get_recent_transactions
from llm_config import MODEL, OPTIONS

CHAT_URL = "http://localhost:11434/api/chat"


def card_misuse_workflow(customer_id: str, complaint: str) -> str:
    # Step 1 and 2 are fixed by code: no model decides them.
    policy = policy_search(customer_id, PolicySearchArgs(query="unauthorised card transaction report"))
    recent = get_recent_transactions(customer_id, RecentTransactionsArgs(limit=5))
    # Step 3: one model call, only to write the reply from known facts.
    prompt = (
        f"Customer complaint: {complaint}\n\nPolicy sections:\n{json.dumps(policy['results'])}\n\n"
        f"Recent transactions:\n{json.dumps(recent['transactions'])}\n\n"
        "In 4 short lines: which transactions on a card look relevant, what the policy says about the "
        "reporting time limit (cite the policy id), and offer to block the card. Do not block anything."
    )
    resp = requests.post(
        CHAT_URL,
        json={"model": MODEL, "messages": [{"role": "user", "content": prompt}], "stream": False,
              "options": {**OPTIONS, "temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 250}},
        timeout=600,
    )
    data = resp.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data["message"]["content"]


if __name__ == "__main__":
    print(card_misuse_workflow("C1001", "There is a card payment I don't recognise. What should I do?"))
