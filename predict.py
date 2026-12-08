"""Ask a model every question in data.jsonl and write predictions.jsonl for eval.py.

The model is called through any OpenAI-compatible chat endpoint (OpenAI,
OpenRouter, a local Ollama or vLLM server). Standard library only.

Usage:
    export OPENAI_BASE_URL=http://localhost:11434/v1   # Ollama; default is https://api.openai.com/v1
    export OPENAI_API_KEY=...                           # not needed for a local server
    python3 predict.py --model llama3.1 --limit 5      # try five questions first
    python3 predict.py --model llama3.1                # all 78
    python3 eval.py predictions.jsonl

    python3 predict.py --reference                     # no model: writes the reference
                                                       # answers, to test the pipeline

To use another client (Anthropic SDK, transformers, a RAG system), replace ask().
"""
import argparse
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

SYSTEM_PROMPT = (
    "You answer questions on Saudi Arabian real estate law. "
    "Reply with the short answer only, in English, with no explanation: "
    "a number with its unit written in digits (for example '45 days', 'SAR 7,500', '3%'), "
    "a name, a short phrase, or 'yes' / 'no'."
)


def ask(question: str, model: str) -> str:
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    body = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
    }
    req = urllib.request.Request(
        base + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", "none"),
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)["choices"][0]["message"]["content"].strip()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write predictions.jsonl for the Saudi Real Estate Law Q&A benchmark.")
    ap.add_argument("--model", help="model name sent to the endpoint")
    ap.add_argument("--lang", choices=["en", "ar"], default="en", help="ask question_en or question_ar (answers stay in English)")
    ap.add_argument("--limit", type=int, help="only the first N questions")
    ap.add_argument("--reference", action="store_true", help="write the reference answers instead of calling a model")
    ap.add_argument("--data", default=os.path.join(HERE, "data.jsonl"))
    ap.add_argument("--out", default="predictions.jsonl")
    args = ap.parse_args(argv)
    if not args.model and not args.reference:
        ap.error("give --model NAME, or --reference to test the pipeline without a model")

    if not os.path.exists(args.data):
        sys.exit(f"error: {args.data} not found. Put data.jsonl next to predict.py, or pass --data PATH.")
    with open(args.data, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    rows = rows[: args.limit] if args.limit else rows

    with open(args.out, "w", encoding="utf-8") as out:
        for i, row in enumerate(rows, 1):
            if args.reference:
                pred = row["short_answer"]
            else:
                pred = ask(row[f"question_{args.lang}"], args.model)
                print(f"[{i}/{len(rows)}] {row['id']}: {pred}", file=sys.stderr)
            out.write(json.dumps({"id": row["id"], "prediction": pred}, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} predictions to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
