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

Every answer, with its grade and the grader's note, is in [`results/2026-12-08/answers.jsonl`](https://huggingface.co/datasets/omran-intelligence/saudi-real-estate-law-qa/blob/main/results/2026-12-08/answers.jsonl).
A fifth model, Grok 4.7, was started and stopped at our $3 cost limit before it finished, so it is not reported.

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
