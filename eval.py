"""Score predictions against data.jsonl by exact match on short_answer.

Usage:
    python3 eval.py predictions.jsonl [--data data.jsonl] [--errors]

predictions.jsonl: one JSON object per line, {"id": "...", "prediction": "..."}.
Matching is exact after light normalisation (case, whitespace, thousands
separators, Arabic-Indic digits, trailing punctuation, "SAR"/"riyals" spelling).
Missing ids score 0. --errors prints every item the predictions got wrong.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٪", "01234567890123456789%")


def normalise(text: str) -> str:
    t = str(text).strip().lower().translate(ARABIC_DIGITS)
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
    ap = argparse.ArgumentParser(description="Exact-match scorer for the Saudi Real Estate Law Q&A benchmark.")
    ap.add_argument("predictions", help="JSONL file, one {\"id\", \"prediction\"} object per line")
    ap.add_argument("--data", default=os.path.join(HERE, "data.jsonl"), help="benchmark file (default: data.jsonl next to this script)")
    ap.add_argument("--errors", action="store_true", help="list the items scored wrong")
    args = ap.parse_args(argv)
    data, preds = load_jsonl(args.data), load_jsonl(args.predictions)

    known = {r["id"] for r in data}
    given = {p["id"] for p in preds}
    if known - given:
        print(f"warning: {len(known - given)} of {len(known)} items have no prediction and score 0", file=sys.stderr)
    if given - known:
        print(f"warning: {len(given - known)} prediction ids are not in the benchmark and were ignored", file=sys.stderr)

    correct, total, per_diff = score(data, preds)
    print(f"exact_match: {correct}/{total} = {correct / total:.3f}")
    for diff, (c, n) in sorted(per_diff.items()):
        print(f"  {diff}: {c}/{n} = {c / n:.3f}")

    if args.errors:
        pred_by_id = {p["id"]: p.get("prediction", "") for p in preds}
        for row in data:
            got = pred_by_id.get(row["id"], "")
            if normalise(got) != normalise(row["short_answer"]):
                print(f"{row['id']}  expected: {row['short_answer']!r}  got: {got!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
