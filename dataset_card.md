---
license: cc-by-4.0
language:
- en
- ar
task_categories:
- question-answering
tags:
- legal
- arabic
- real-estate
- saudi-arabia
- benchmark
pretty_name: Saudi Real Estate Law Q&A Benchmark
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: test
    path: data.jsonl
---

# Saudi Real Estate Law Q&A Benchmark

78 questions on Saudi real estate law, each asked in English and in Arabic, with a short
answer you can score automatically and a link to the official text it comes from. Use it
to see what a language model gets right about Saudi property tax, foreign ownership, the
Riyadh rent rules, brokerage, white land fees, off-plan sales and strata ownership.

The dataset holds legal rules only: no market statistics, prices or transaction data.

## Load it

```python
from datasets import load_dataset

ds = load_dataset("omran-intelligence/saudi-real-estate-law-qa", split="test")
print(ds[19]["question_en"], "->", ds[19]["short_answer"])
```

```
Within how many days can a decision of the violations committee under the 2025 foreign ownership law be challenged before the Administrative Court? -> 60 days
```

## Score a model

Write one line per item to `predictions.jsonl`, as `{"id": "sare-020", "prediction": "60 days"}`.
Download `eval.py` and `data.jsonl` from the Files tab into the same folder (`eval.py` reads
`data.jsonl` from its own folder, or from `--data PATH`), then run:

```
python3 eval.py predictions.jsonl --errors
```

`predict.py` (Files tab, standard library only, also needs `data.jsonl` next to it) does
the asking for you through any OpenAI-compatible endpoint, including a local Ollama or
vLLM server:
`python3 predict.py --model <name>`. Run `python3 predict.py --reference` first to check
the pipeline: it writes the reference answers and must score 78/78.

`eval.py` counts exact matches on `short_answer` after removing format differences: case,
spaces, markdown and quotes, thousands separators, Arabic-Indic digits, number words
("sixty days" matches "60 days"), "million", "percent", "three quarters" as 75%, the
currency before or after the amount, and "REGA" for "Real Estate General Authority".
Extra words still score 0 ("1 property" against "1"). 17 short answers are phrases of
four words or more that a model may word differently, so read the `--errors` list or
grade `answer_en` with a judge model for those.

## Contents

| Topic | Items |
|---|---|
| Law of Real Estate Ownership by Non-Saudis (2025) | 15 |
| Riyadh rent measures of September 2025 (rent freeze, Ejar, renewal) | 14 |
| Real Estate Brokerage Law | 13 |
| White land fees, implementing regulation of August 2025 | 11 |
| Real Estate Transaction Tax | 10 |
| Off-plan sale and lease (Wafi) | 9 |
| Strata ownership (real estate units) | 6 |

By difficulty: 10 easy, 45 medium, 23 hard. One split, `test`.

| Field | Content |
|---|---|
| `id` | `sare-001` to `sare-078` |
| `question_en`, `question_ar` | the question in English and in Arabic |
| `answer_en`, `answer_ar` | a full answer in one or two sentences |
| `short_answer` | the part scored by `eval.py`, in English |
| `source_title`, `source_url` | the official text the answer was checked against (Umm al-Qura gazette, REGA or ZATCA) |
| `as_of_date` | the date the law was checked (2026-12-08) |
| `difficulty` | `easy`, `medium` or `hard` |

## How it was built and its limits

Each answer was checked against the official text at `source_url`. 88 items were drafted;
the 10 whose source could not be fetched or confirmed were dropped.

- The law is stated as at 2026-12-08 and may since have been amended.
- The transaction tax items rely on ZATCA's simplified guide of May 2024. New implementing regulations took effect in 2025.
- This is not legal advice.

Source code and the item list: [github.com/omran-intelligence/saudi-real-estate-law-qa](https://github.com/omran-intelligence/saudi-real-estate-law-qa).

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

CC BY 4.0. Reuse is free if you credit Omran Intelligence.

Built by [Omran Intelligence](https://omranintelligence.com), Saudi real estate data.
Plain-English notes on these laws: [Omran Insights](https://omranintelligence.com/insights/).
