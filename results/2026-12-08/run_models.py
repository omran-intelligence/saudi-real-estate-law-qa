"""Script used for the 8 December 2026 run: asks every question, in English and in Arabic,
to several models through OpenRouter and writes the raw answers with the cost of each call.
It stops sending new questions once the total cost passes CAP dollars.

Usage: OPENROUTER_API_KEY=... TAG=full CAP=3 python3 run_models.py model1,model2 [limit]
"""
import json, os, sys, threading, time, urllib.request, concurrent.futures as cf
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, REPO)
from predict import SYSTEM_PROMPT  # same prompt as the public script
OUT = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ["OPENROUTER_API_KEY"]
CAP = float(os.environ.get("CAP", "3.0"))
MODELS = sys.argv[1].split(",")
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else None
LANGS = os.environ.get("LANGS", "en,ar").split(",")
rows = [json.loads(l) for l in open(f"{REPO}/data.jsonl", encoding="utf-8") if l.strip()]
rows = rows[:LIMIT] if LIMIT else rows
lock = threading.Lock(); spent = [0.0]; stop = [False]

def call(model, q):
    body = {"model": model, "temperature": 0, "max_tokens": 4000, "usage": {"include": True},
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": q}]}
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json",
                "Authorization": "Bearer " + KEY, "X-Title": "saudi-re-law-qa"})
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            if "choices" not in d:
                raise RuntimeError(str(d)[:300])
            return d
        except Exception as e:
            err = e
            time.sleep(3 * (attempt + 1))
    return {"error": str(err)}

def job(model, lang, row):
    if stop[0]:
        return None
    d = call(model, row[f"question_{lang}"])
    cost = (d.get("usage") or {}).get("cost", 0) or 0
    with lock:
        spent[0] += cost
        if spent[0] > CAP:
            stop[0] = True
    msg = (d.get("choices") or [{}])[0].get("message", {}) if "choices" in d else {}
    return {"model": model, "resolved_model": d.get("model"), "provider": d.get("provider"), "lang": lang,
            "id": row["id"], "prediction": (msg.get("content") or "").strip(), "cost": cost,
            "usage": d.get("usage"), "error": d.get("error")}

tag = os.environ.get("TAG", "run")
results = []
with cf.ThreadPoolExecutor(12) as ex:
    futs = [ex.submit(job, m, lang, r) for m in MODELS for lang in LANGS for r in rows]
    for f in cf.as_completed(futs):
        r = f.result()
        if r: results.append(r)
with open(f"{OUT}/{tag}.jsonl", "w", encoding="utf-8") as fh:
    for r in sorted(results, key=lambda r: (r["model"], r["lang"], r["id"])):
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
by = {}
for r in results:
    k = (r["model"], r["lang"]); b = by.setdefault(k, [0, 0.0, 0, set()])
    b[0] += 1; b[1] += r["cost"]; b[2] += bool(r["error"]); b[3].add(r["resolved_model"])
for k, b in sorted(by.items()):
    print(k, "n=", b[0], "cost=%.4f" % b[1], "errors=", b[2], b[3])
print("TOTAL cost %.4f stopped=%s" % (spent[0], stop[0]))
