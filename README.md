# Saudi Real Estate Law Q&A Benchmark

78 questions on Saudi real estate law, each asked in English and in Arabic, with a
short answer you can score automatically and a link to the official text it comes from.
Use it to see what a language model gets right about Saudi property tax, foreign
ownership, the Riyadh rent rules, brokerage, white land fees, off-plan sales and strata
ownership.

Also on Hugging Face: [omran-intelligence/saudi-real-estate-law-qa](https://huggingface.co/datasets/omran-intelligence/saudi-real-estate-law-qa).

## Results, 8 December 2026

We asked four models all 78 questions, once in English and once in Arabic. Correct answers
out of 78:

| Model | Asked in English | Asked in Arabic |
|---|---|---|
| GPT Chat Latest (OpenAI, the Instant model used in ChatGPT) | 69 | 71 |
| Gemini 4 Hydrogen (Google) | 67 | 67 |
| Claude Sonnet 5.5 (Anthropic) | 50 | 51 |
| DeepSeek V4 Pro 0813 (DeepSeek) | 37 | 37 |

How the run was done:

- Each model got the system prompt in `predict.py`, through OpenRouter, at temperature 0 where the model accepts it, with no web search. So this measures what a model knows on its own, not what a chatbot app finds when it searches.
- Each reply was limited to 4,000 tokens. Gemini spent all of them thinking on 4 English and 7 Arabic questions and gave no answer; those count as wrong.
- `eval.py` accepts only answers that match the short answer once format is removed. It rejected 351 of the 624 answers. 11 of them were Gemini's empty replies; many of the other 340 were right but worded differently ("The seller (real estate transferor)"). Each of those 340 was graded against `answer_en` by two separate graders that saw neither the model's name nor the other grader's verdict. They agreed on 335; a third grader settled the other 5. The graders were Claude Opus 5.5 agents, so a Claude model graded a field that includes a Claude model; the model names were hidden from them.
- Four reference answers that graders questioned were checked again against the official text. All four held.
- Four questions were missed by every model in English: sare-051, sare-052, sare-065 and sare-067.

Every answer, with its grade and the grader's note, is in [`results/2026-12-08/answers.jsonl`](results/2026-12-08/answers.jsonl).
A fifth model, Grok 4.7, was started and stopped at our $3 cost limit before it finished, so it is not reported.

## Run it

Python 3.8 or later, standard library only. First check the pipeline without a model
(`--reference` writes the reference answers, so the score must be 78/78):

```
git clone https://github.com/omran-intelligence/saudi-real-estate-law-qa
cd saudi-real-estate-law-qa
python3 predict.py --reference
python3 eval.py predictions.jsonl
```

```
wrote 78 predictions to predictions.jsonl
exact_match: 78/78 = 1.000
  easy: 10/10 = 1.000
  hard: 23/23 = 1.000
  medium: 45/45 = 1.000
```

Then point `predict.py` at your model. It talks to any OpenAI-compatible chat endpoint
(OpenAI, OpenRouter, a local Ollama or vLLM server):

```
export OPENAI_BASE_URL=http://localhost:11434/v1   # Ollama here; the default is https://api.openai.com/v1
export OPENAI_API_KEY=...                           # not needed for a local server
python3 predict.py --model llama3.1 --limit 5      # five questions, to check the setup
python3 predict.py --model llama3.1                # all 78, writes predictions.jsonl
python3 eval.py predictions.jsonl --errors         # score, then list every miss
```

`--lang ar` asks `question_ar` instead. The prompt asks the model for the short answer
in English either way, because `short_answer` is in English. To use another client,
replace the `ask()` function in `predict.py`.

### With the Hugging Face `datasets` library

```python
import json
from datasets import load_dataset

ds = load_dataset("omran-intelligence/saudi-real-estate-law-qa", split="test")

def my_model(question):
    return ""  # call your model here and return its short answer

with open("predictions.jsonl", "w", encoding="utf-8") as f:
    for row in ds:
        f.write(json.dumps({"id": row["id"], "prediction": my_model(row["question_en"])}) + "\n")
```

Then put `eval.py` and `data.jsonl` in the same folder as `predictions.jsonl` (both are in
this repository and in the dataset's Files tab) and run `python3 eval.py predictions.jsonl`.
`eval.py` reads `data.jsonl` from its own folder unless you pass `--data PATH`.

## One item

```json
{
  "id": "sare-020",
  "question_en": "Within how many days can a decision of the violations committee under the 2025 foreign ownership law be challenged before the Administrative Court?",
  "question_ar": "خلال كم يوماً يجوز الاعتراض على قرارات لجنة المخالفات في نظام تملك غير السعوديين أمام المحكمة الإدارية؟",
  "answer_en": "Within 60 days of notification.",
  "answer_ar": "خلال ستين يوماً من تاريخ التبليغ.",
  "short_answer": "60 days",
  "source_title": "Law of Real Estate Ownership by Non-Saudis (Umm al-Qura gazette, published 25 July 2025)",
  "source_url": "https://www.uqn.gov.sa/details?p=27293",
  "as_of_date": "2026-12-08",
  "difficulty": "medium"
}
```

## What it covers

| Topic | Items | Background reading |
|---|---|---|
| Law of Real Estate Ownership by Non-Saudis (2025) | 15 | [Foreign property ownership](https://omranintelligence.com/insights/saudi-foreign-property-ownership/) |
| Riyadh rent measures of September 2025 (rent freeze, Ejar, renewal) | 14 | [Riyadh rent freeze](https://omranintelligence.com/insights/riyadh-rent-freeze/) |
| Real Estate Brokerage Law | 13 | [FAL brokerage licence](https://omranintelligence.com/insights/saudi-real-estate-brokerage-license/) |
| White land fees, implementing regulation of August 2025 | 11 | [White land fees](https://omranintelligence.com/insights/saudi-white-land-tax/) |
| Real Estate Transaction Tax | 10 | [Transaction tax](https://omranintelligence.com/insights/real-estate-transaction-tax-saudi-arabia/) |
| Off-plan sale and lease (Wafi) | 9 | [Wafi licence](https://omranintelligence.com/insights/off-plan-sales-saudi-arabia/) |
| Strata ownership (real estate units) | 6 | |

By difficulty: 10 easy, 45 medium, 23 hard. The sources are the Umm al-Qura official
gazette, the Real Estate General Authority (REGA) and the Zakat, Tax and Customs
Authority (ZATCA). The dataset holds legal rules only: no market statistics, prices or
transaction data.

## Fields

| Field | Content |
|---|---|
| `id` | `sare-001` to `sare-078` |
| `question_en`, `question_ar` | the question in English and in Arabic |
| `answer_en`, `answer_ar` | a full answer in one or two sentences, for judge-model or human grading |
| `short_answer` | the part scored by `eval.py`, in English: a number with its unit, a name, a phrase, or yes/no |
| `source_title`, `source_url` | the official text the answer was checked against |
| `as_of_date` | the date the law was checked (2026-12-08 for every item) |
| `difficulty` | `easy`, `medium` or `hard` |

## Scoring

`eval.py` counts a prediction as correct when it equals `short_answer` once format
differences are removed from both sides. It ignores case, extra spaces, markdown bold,
backticks, double quotes, thousands separators, trailing punctuation and a leading
"the". It reads Arabic-Indic digits as 0-9 and number words as digits, so "sixty days"
matches "60 days". "1 million" becomes 1000000, "percent" becomes "%", and "three
quarters" or "3/4" becomes 75%. "Riyals", "SR" and "SAR" are the same currency,
written before or after the amount. "REGA" matches "Real Estate General Authority",
and "Mecca" and "Medina" match "Makkah" and "Madinah". The script prints the overall
score and the score by difficulty. Missing ids score 0 and are reported.

Anything more than format still scores 0: "1 property" against "1", or "within 60 days"
against "60 days". 17 of the 78 short answers are phrases of four words or more, such
as "non-payment, structural defects, own use", and a model that knows the rule will
often word them differently. Read the `--errors` list, or grade `answer_en` with a judge
model or by hand for those items. With 78 items, one answer moves the score by about
1.3 points.

## Files

| File | Content |
|---|---|
| `data.jsonl` | the benchmark, one JSON object per line |
| `predict.py` | asks a model every question and writes `predictions.jsonl` |
| `eval.py` | the exact-match scorer |
| `build_data.py` | the curated item list that generates `data.jsonl` |
| `test_eval.py` | schema and scorer checks: `python3 test_eval.py` |
| `dataset_card.md` | the Hugging Face dataset card |
| `results/2026-12-08/` | the 8 December 2026 run: every answer with its grade, and the script that sent the questions |

## How it was built and its limits

Each answer was checked against the official text at `source_url`. 88 items were
drafted; the 10 whose source could not be fetched or confirmed were dropped.

- The law is stated as it stood on 2026-12-08. Laws and implementing regulations change, so check the source before relying on an answer.
- The transaction tax items come from ZATCA's simplified guide of May 2024. New implementing regulations took effect in 2025; the rate and the first-dwelling relief here were checked against the guide only.
- This is not legal advice.

## Citation

```bibtex
@misc{omran_saudi_re_law_qa_2026,
  title        = {Saudi Real Estate Law Q\&A Benchmark},
  author       = {{Omran Intelligence}},
  year         = {2026},
  howpublished = {\url{https://huggingface.co/datasets/omran-intelligence/saudi-real-estate-law-qa}},
  note         = {78 items, law as of 2026-12-08. CC BY 4.0}
}
```

## Licence

CC BY 4.0 (see `LICENSE`). Reuse is free if you credit Omran Intelligence. The laws
themselves are official public texts.

Built by [Omran Intelligence](https://omranintelligence.com), Saudi real estate data.
Plain-English notes on these laws are in [Omran Insights](https://omranintelligence.com/insights/).
