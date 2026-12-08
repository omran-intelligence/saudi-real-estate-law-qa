# Saudi Real Estate Law Q&A Benchmark

A small bilingual (English / Arabic) question-answer benchmark for testing how well
AI models know Saudi Arabian real estate law and regulation. It contains 88 items.

Topics covered:

- Real Estate Transaction Tax (5% tax on property disposals)
- Law of Real Estate Ownership by Non-Saudis (published July 2025)
- Riyadh rent measures of September 2025 (five-year rent freeze, Ejar registration, automatic renewal)
- Real Estate Brokerage Law
- White land fees (implementing regulation of August 2025)
- Law of Sale and Lease of Off-Plan Real Estate Projects (the "Wafi" regime)
- Law of Ownership, Subdivision and Management of Real Estate Units (strata ownership)

Every answer was checked by hand against the official text linked in `source_url`.
Sources are the Umm al-Qura official gazette, the Real Estate General Authority and
the Zakat, Tax and Customs Authority. Any fact we could not confirm in an official text was dropped.
The dataset contains no market statistics, prices or transaction data. It covers legal rules only.

## Files

| File | Content |
|---|---|
| `data.jsonl` | the benchmark, one JSON object per line |
| `eval.py` | scorer that checks for an exact match on `short_answer` |
| `build_data.py` | the curated source list that generates `data.jsonl` |
| `test_eval.py` | schema and scorer self-checks |
| `dataset_card.md` | Hugging Face dataset card |

## Fields

`id`, `question_en`, `question_ar`, `answer_en`, `answer_ar`, `short_answer`,
`source_title`, `source_url`, `as_of_date`, `difficulty` (`easy` / `medium` / `hard`).

## Usage

Ask your model each `question_en` (or `question_ar`). Write one line per item to
`predictions.jsonl` as `{"id": "sare-001", "prediction": "5%"}`, then run:

```
python3 eval.py predictions.jsonl
```

The scorer reports overall exact-match accuracy and accuracy by difficulty. Before
comparing, it lowercases the text, collapses whitespace, removes thousands separators
and treats "riyals" and "SAR" as the same. Use `answer_en` / `answer_ar` for
LLM-judged or human grading of free-form answers.

Self-check: `python3 test_eval.py`. Only the Python standard library is needed.

## Caveats

- The law is stated as it stood on `as_of_date` (2026-12-08). Laws and implementing regulations change, so check the source before you rely on an answer.
- The Real Estate Transaction Tax items come from ZATCA's simplified guide of May 2024. New implementing regulations took effect in 2025. The rate and the first-dwelling relief in this dataset were checked against the guide only.
- This dataset is not legal advice.

## Licence

CC BY 4.0. You may reuse the data if you credit Omran Intelligence.
The underlying laws are official public texts.

Built by Omran Intelligence (https://omranintelligence.com), Saudi real-estate data.
