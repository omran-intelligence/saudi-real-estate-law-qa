"""Score predictions against data.jsonl by exact match on short_answer.

Usage:
    python3 eval.py predictions.jsonl [--data data.jsonl] [--errors]

predictions.jsonl: one JSON object per line, {"id": "...", "prediction": "..."}.
Matching is exact after normalisation of format only: case, whitespace,
markdown and quotes, thousands separators, Arabic-Indic digits, number words
("five" -> 5), "million", "percent", simple fractions ("three quarters" -> 75%),
currency name and position ("200,000 riyals" -> "SAR 200000"), a leading "the",
and a few name variants (REGA, Makkah, Madinah). Missing ids score 0.
--errors prints every item the predictions got wrong.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٪", "01234567890123456789%")

NUMBER_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
NUMBER_WORDS.update({w: 10 * i for i, w in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
SCALES = {"hundred": 100, "thousand": 1000, "million": 1000000}
_W = "|".join(sorted(list(NUMBER_WORDS) + list(SCALES), key=len, reverse=True))  # "sixty" before "six"
NUMBER_RUN = re.compile(rf"\b(?:{_W})(?:(?:[\s-]+|\s+and\s+)(?:{_W}))*\b")

FRACTIONS = [(r"three[\s-]quarters?|3/4", "75%"), (r"(?:one|a)[\s-]quarter|1/4", "25%"),
             (r"(?:one|a)[\s-]half|half|1/2", "50%")]
NAMES = [(r"real estate general authority(?: \(rega\))?", "rega"), (r"mecca", "makkah"),
         (r"medina|madina", "madinah")]


def _words_to_number(match):
    total = current = 0
    for word in re.findall(rf"\b(?:{_W})\b", match.group(0)):
        if word in NUMBER_WORDS:
            current += NUMBER_WORDS[word]
        elif word == "hundred":
            current = max(current, 1) * 100
        else:
            total += max(current, 1) * SCALES[word]
            current = 0
    return str(total + current)


def normalise(text: str) -> str:
    t = str(text).strip().lower().translate(ARABIC_DIGITS)
    t = t.replace("’", "'").replace("‘", "'")
    t = re.sub(r"[*`\"“”]", "", t)                    # markdown bold, code, double quotes
    t = t.strip(" .;:'")
    t = re.sub(r"(?<=\d)[,٬](?=\d{3})", "", t)       # 1,000,000 -> 1000000
    t = re.sub(r"(\d+(?:\.\d+)?)\s*million\b",       # 1.5 million -> 1500000
               lambda m: f"{float(m.group(1)) * 1000000:.0f}", t)
    for pattern, repl in FRACTIONS:
        t = re.sub(rf"\b(?:{pattern})(?!\w)", repl, t)
    t = NUMBER_RUN.sub(_words_to_number, t)            # one hundred and eighty -> 180
    t = re.sub(r"\s*(?:per\s*cent|percent)\b", "%", t)
    t = re.sub(r"\s*%", "%", t)
    t = re.sub(r"\b(saudi riyals?|riyals?|sr)\b", "sar", t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*sar\b", r"sar \1", t)  # 200000 sar -> sar 200000
    t = re.sub(r"\bsar\s*(?=\d)", "sar ", t)
    for pattern, repl in NAMES:
        t = re.sub(rf"\b(?:{pattern})(?!\w)", repl, t)
    t = re.sub(r"^the\s+", "", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip(" .;:'")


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
    if not os.path.exists(args.data):
        sys.exit(f"error: {args.data} not found. Put data.jsonl next to eval.py, or pass --data PATH.")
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
