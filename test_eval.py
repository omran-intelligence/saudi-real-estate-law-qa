"""Minimal self-checks: dataset schema and scorer behaviour. Run: python3 test_eval.py"""
import os
from eval import HERE, load_jsonl, normalise, score

FIELDS = {"id", "question_en", "question_ar", "answer_en", "answer_ar", "short_answer",
          "source_title", "source_url", "as_of_date", "difficulty"}

data = load_jsonl(os.path.join(HERE, "data.jsonl"))
ids = [r["id"] for r in data]
assert len(ids) == len(set(ids)), "duplicate ids"
for r in data:
    assert set(r) == FIELDS, r["id"]
    assert all(str(v).strip() for v in r.values()), r["id"]
    assert r["difficulty"] in {"easy", "medium", "hard"}
    assert r["source_url"].startswith(("https://www.uqn.gov.sa/", "https://rega.gov.sa/", "https://zatca.gov.sa/"))

gold = [{"id": r["id"], "prediction": r["short_answer"]} for r in data]
assert score(data, gold)[0] == len(data)
assert score(data, [])[0] == 0
assert normalise("SAR 1,000,000") == normalise("sar 1000000")
assert normalise("5 %") == "5%"
assert normalise("٥٪") == "5%"
assert normalise("SR ١٬٠٠٠٬٠٠٠") == normalise("SAR 1,000,000")

# Same answer, different format: must match.
SAME = [
    ("1,000,000 SAR", "SAR 1,000,000"), ("SAR 1 million", "SAR 1,000,000"), ("200000 riyals", "SAR 200,000"),
    ("5 percent", "5%"), ("five per cent", "5%"), ("**60 days**", "60 days"), ('"60 days"', "60 days"),
    ("sixty days", "60 days"), ("one hundred and eighty days", "180 days"), ("five years", "5 years"),
    ("one", "1"), ("three quarters", "75%"), ("3/4", "75%"), ("REGA", "Real Estate General Authority"),
    ("Real Estate General Authority board", "REGA board"), ("Mecca and Medina", "Makkah and Madinah"),
    ("The seller", "seller"),
]
for a, b in SAME:
    assert normalise(a) == normalise(b), (a, normalise(a), normalise(b))

# Different answers: must not match.
DIFFERENT = [("6 days", "60 days"), ("15%", "5%"), ("SAR 100,000", "SAR 1,000,000"), ("50%", "75%"),
             ("2", "1"), ("no", "yes"), ("tenant", "seller")]
for a, b in DIFFERENT:
    assert normalise(a) != normalise(b), (a, b)

print(f"ok: {len(data)} rows")
