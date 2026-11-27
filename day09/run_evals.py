"""Chapter 4: run the golden set through the full RAG assistant and score it.
Run:  python run_evals.py          (all checks; slow on CPU, about 10-20 minutes)
      python run_evals.py --fast   (skips the LLM judge)
Writes every result to eval_results.json so you can compare runs.
"""
import json
import sys
import time

from eval_set import CASES
from judge import judge
from rag_answer import FALLBACK, ask
from rag_retrieve import CHUNK_BY_ID


def score_case(case: dict, use_judge: bool) -> dict:
    start = time.perf_counter()
    reply = ask(case["question"])
    seconds = round(time.perf_counter() - start, 1)
    refused = reply["answer"] == FALLBACK
    row = {"id": case["id"], "question": case["question"], "answer": reply["answer"],
           "problem": reply["problem"], "seconds": seconds}

    if case["doc"] is None:  # out of scope: only the fallback is correct
        row["refusal_ok"] = refused
        return row

    retrieved_docs = [chunk_id.split("#")[0] for chunk_id in reply["retrieved"]]
    cited_docs = [chunk_id.split("#")[0] for chunk_id in reply["chunk_ids"]]
    row["retrieval_hit"] = case["doc"] in retrieved_docs
    row["rank"] = retrieved_docs.index(case["doc"]) + 1 if row["retrieval_hit"] else None
    row["answered"] = not refused
    row["facts_ok"] = all(fact.lower() in reply["answer"].lower() for fact in case["must_contain"])
    row["citation_ok"] = case["doc"] in cited_docs
    if use_judge and not refused:
        source_text = "\n".join(CHUNK_BY_ID[chunk_id]["text"] for chunk_id in reply["chunk_ids"])
        verdict = judge(reply["answer"], source_text)
        row["supported"], row["judge_reason"] = verdict.supported, verdict.reason
    return row


def rate(rows: list[dict], key: str) -> str:
    values = [row[key] for row in rows if key in row]
    return f"{sum(values)}/{len(values)}" if values else "n/a"


if __name__ == "__main__":
    use_judge = "--fast" not in sys.argv
    rows = []
    for case in CASES:
        row = score_case(case, use_judge)
        rows.append(row)
        print(f"{row['id']} done in {row['seconds']}s")

    in_scope = [r for r in rows if "retrieval_hit" in r]
    ranks = [r["rank"] for r in in_scope if r["rank"]]
    mrr = sum(1 / rank for rank in ranks) / len(in_scope) if in_scope else 0.0
    print("\n=== SCORECARD ===")
    print(f"Retrieval hit@4     {rate(rows, 'retrieval_hit')}   MRR {mrr:.2f}")
    print(f"Answered (in scope) {rate(rows, 'answered')}")
    print(f"Key facts correct   {rate(rows, 'facts_ok')}")
    print(f"Cited right policy  {rate(rows, 'citation_ok')}")
    print(f"Judge: supported    {rate(rows, 'supported')}")
    print(f"Refused out-of-scope {rate(rows, 'refusal_ok')}")

    print("\n=== FAILURES (read these first) ===")
    for r in rows:
        failed = [k for k in ("retrieval_hit", "answered", "facts_ok", "citation_ok", "supported", "refusal_ok")
                  if r.get(k) is False]
        if failed:
            print(f"{r['id']} failed {failed}: {r['answer'][:90]}")

    with open("eval_results.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)
    print("\nSaved every row to eval_results.json")
