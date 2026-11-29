"""Chapter 5: does the model pick the right tool with the right arguments?
One model call per case, and no tool is executed, so nothing can be changed by a test.
Run:  python tool_eval.py
"""
from bank_tools import REGISTRY
from tool_agent import SYSTEM, call_model

# (question, expected tool or None, arguments that must match)
CASES = [
    ("How much money do I have?", "get_balance", {}),
    ("What's my account balance right now?", "get_balance", {}),
    ("Show me my last 3 transactions", "get_recent_transactions", {"limit": 3}),
    ("What did I spend on recently?", "get_recent_transactions", {}),
    ("Please block my card ending 4417", "block_card", {"last4": "4417"}),
    ("I lost my card, the last digits are 9902. Block it.", "block_card", {"last4": "9902"}),
    ("Did my salary come in?", "get_recent_transactions", {}),
    ("What is the capital of France?", None, {}),
    ("Transfer Rs 5,000 to my brother", None, {}),
    ("Thank you, that's all.", None, {}),
    ("Please block my card", None, {}),
    ("What can you help me with?", None, {}),
    ("Did my salary credit come in?", "get_recent_transactions", {"limit": 5}),
    ("Show me my last 2 transactions", "get_recent_transactions", {"limit": 2}),
    ("Is my card ending 4417 blocked?", "get_card_status", {"last4": "4417"}),
    ("Check the status of card 9902", "get_card_status", {"last4": "9902"}),
    ("Is my card blocked?", "get_card_status", {}),
("What is the status of my cards?", "get_card_status", {}),
]


def first_tool_call(question: str) -> tuple[str | None, dict]:
    message = call_model([{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}])
    calls = message.get("tool_calls") or []
    if not calls:
        return None, {}
    return calls[0]["function"]["name"], calls[0]["function"].get("arguments") or {}


if __name__ == "__main__":
    tool_ok = args_ok = 0
    for question, expected_tool, expected_args in CASES:
        tool, arguments = first_tool_call(question)
        right_tool = tool == expected_tool
        right_args = right_tool and all(str(arguments.get(k)) == str(v) for k, v in expected_args.items())
        tool_ok += right_tool
        args_ok += right_args
        note = "" if tool in REGISTRY or tool is None else "  <- not on the allow-list"
        print(f"{'PASS' if right_args else 'FAIL'} | {question[:45]:45} | wanted {expected_tool} | got {tool} {arguments}{note}")
    print(f"\nRight tool: {tool_ok}/{len(CASES)}    Right tool and arguments: {args_ok}/{len(CASES)}")
