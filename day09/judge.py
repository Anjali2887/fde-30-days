"""Chapter 4: an LLM judge. Does the cited source really support the answer?
Rule-based checks can't tell this; a second model call can, with a strict rubric.
"""
import re
import requests
from pydantic import BaseModel, ValidationError

from llm_config import MODEL, OPTIONS

CHAT_URL = "http://localhost:11434/api/chat"

RUBRIC = (
    "You are a careful bank policy auditor. Compare the ANSWER only with the SOURCE. "
    "Mark supported = true when every fact in the ANSWER is directly supported by the SOURCE. "
    "The ANSWER may be shorter or use different wording from the SOURCE. "
    "Numbers, amounts and time limits are supported if the same information appears in the SOURCE. "
    "Do not mark an answer unsupported just because it contains a number or time limit. "
    "Mark supported = false only when the answer contains a fact that is missing from or contradicts the SOURCE. "
    "Do not use outside knowledge. "
    "Give a one-sentence reason. Reply only with JSON."
)


class Verdict(BaseModel):
    supported: bool
    reason: str


def judge(answer: str, source_text: str) -> Verdict:
    answer = re.sub(r"\s*\[S\d+\]", "", answer) # citation tags are not facts
    resp = requests.post(
        CHAT_URL,
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": RUBRIC},
                {"role": "user", "content": f'SOURCE:\n"""\n{source_text}\n"""\n\nANSWER:\n"""\n{answer}\n"""'},
            ],
            "stream": False,
            "format": Verdict.model_json_schema(),
            "options": {**OPTIONS, "temperature": 0, "seed": 42, "num_predict": 150},
        },
        timeout=600,
    )
    data = resp.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    try:
        return Verdict.model_validate_json(data["message"]["content"])
    except ValidationError:
        return Verdict(supported=False, reason="judge did not return valid JSON")
