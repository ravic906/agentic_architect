"""Score agent.py against golden.csv, per the conventions in scoring.md."""
import csv
import json
import re
from pathlib import Path

import agent

BASE_DIR = Path(__file__).resolve().parent
JSON_OBJECT_RE = re.compile(r"\{[^{}]*\}")

# $ per million tokens (input, output)
PRICING = {
    "claude-sonnet-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


def extract_answer(reply_text):
    # score.py reads the LAST JSON object in the reply
    matches = JSON_OBJECT_RE.findall(reply_text)
    if not matches:
        return None, "missing JSON"
    try:
        obj = json.loads(matches[-1])
    except json.JSONDecodeError:
        return None, "missing JSON"
    if "answer" not in obj:
        return None, "missing JSON"
    return obj["answer"], None


def normalize(value):
    # numbers: round to 2 decimals; names/IDs: lowercase + trim
    try:
        return round(float(value), 2)
    except (TypeError, ValueError):
        return str(value).strip().lower()


def grade(expected, got):
    return normalize(expected) == normalize(got)


def main():
    with open(BASE_DIR / "eval_dataset.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    failed_ids = []
    correct = 0

    for row in rows:
        qid, question, expected = row["id"], row["question"], row["expected"]
        print(f"\n===== Q{qid}: {question} =====")

        try:
            reply = agent.ask(question)
        except Exception as e:
            print(f"CRASH: {type(e).__name__}: {e}")
            failed_ids.append(qid)
            continue

        got, err = extract_answer(reply)
        if err:
            print(f"WRONG ({err}). Reply:\n{reply}")
            failed_ids.append(qid)
            continue

        if grade(expected, got):
            print(f"CORRECT. expected={expected!r} got={got!r}")
            correct += 1
        else:
            print(f"WRONG. expected={expected!r} got={got!r}")
            failed_ids.append(qid)

    total = len(rows)
    print(f"\nAccuracy: {correct}/{total} ({100 * correct / total:.1f}%)")
    print(f"Failed question IDs: {failed_ids}")

    print(f"\nModel: {agent.model}")
    print(f"Total input tokens: {agent.total_in}")
    print(f"Total output tokens: {agent.total_out}")
    if agent.model in PRICING:
        in_price, out_price = PRICING[agent.model]
        cost = agent.total_in / 1_000_000 * in_price + agent.total_out / 1_000_000 * out_price
        print(f"Estimated cost: ${cost:.4f}")


if __name__ == "__main__":
    main()
