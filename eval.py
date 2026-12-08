"""Score predictions against data.jsonl by exact match on short_answer.

Usage:
    python3 eval.py predictions.jsonl [--data data.jsonl]

predictions.jsonl: one JSON object per line, {"id": "...", "prediction": "..."}.
Matching is exact after light normalisation (case, whitespace, thousands
separators, trailing punctuation, "SAR"/"riyals" spelling). Missing ids score 0.
"""
import argparse
import json
import re
import sys


def normalise(text: str) -> str:
    t = str(text).strip().lower()
    t = t.replace("’", "'")
    t = re.sub(r"(?<=\d)[,٬](?=\d{3})", "", t)  # 1,000,000 -> 1000000
    t = re.sub(r"\b(saudi riyals?|riyals?|sr)\b", "sar", t)
    t = re.sub(r"\s*%", "%", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip(" .;:")


def load_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def score(data, preds):
    pred_by_id = {p["id"]: p.get("prediction", "") for p in preds}
    per_diff, correct = {}, 0
    for row in data:
        ok = normalise(pred_by_id.get(row["id"], "")) == normalise(row["short_answer"])
        correct += ok
        d = per_diff.setdefault(row["difficulty"], [0, 0])
        d[0] += ok
        d[1] += 1
    return correct, len(data), per_diff


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("predictions")
    ap.add_argument("--data", default="data.jsonl")
    args = ap.parse_args(argv)
    correct, total, per_diff = score(load_jsonl(args.data), load_jsonl(args.predictions))
    print(f"exact_match: {correct}/{total} = {correct / total:.3f}")
    for diff, (c, n) in sorted(per_diff.items()):
        print(f"  {diff}: {c}/{n} = {c / n:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
