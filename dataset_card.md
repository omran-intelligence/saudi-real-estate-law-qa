---
license: cc-by-4.0
language:
- en
- ar
task_categories:
- question-answering
tags:
- legal
- real-estate
- saudi-arabia
- benchmark
pretty_name: Saudi Real Estate Law Q&A Benchmark
size_categories:
- n<1K
configs:
- config_name: default
  data_files: data.jsonl
---

# Saudi Real Estate Law Q&A Benchmark

88 bilingual (English/Arabic) question-answer pairs on Saudi real estate law and regulation:
the Real Estate Transaction Tax, the 2025 law on real estate ownership by non-Saudis, the 2025 Riyadh rent
measures and Ejar, the Real Estate Brokerage Law, white land fees, off-plan sale and lease,
and strata (real estate units) ownership.

Each row has a long answer in both languages, a `short_answer` for exact-match scoring,
the official source (Umm al-Qura gazette, Real Estate General Authority or ZATCA), an
`as_of_date` and a difficulty label. Every answer was checked against the linked official text.
Items that could not be verified were removed. The dataset contains no market statistics or prices.

## Scoring

`eval.py` (in the repository) computes exact match on `short_answer` after light normalisation.

## Limitations

The laws are stated as at 2026-12-08 and may since have been amended. The tax items rely on ZATCA's
2024 simplified guide. This dataset is not legal advice.

## Licence and attribution

CC BY 4.0. Built by Omran Intelligence (https://omranintelligence.com), Saudi real-estate data.
