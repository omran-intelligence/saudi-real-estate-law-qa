# Run of 8 December 2026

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

Every answer, with its grade and the grader's note, is in [`results/2026-12-08/answers.jsonl`](answers.jsonl).
A fifth model, Grok 4.7, was started and stopped at our $3 cost limit before it finished, so it is not reported.

`answers.jsonl` fields: `model`, `openrouter_id`, `asked_in`, `id` (the benchmark item), `answer` (the model's reply, unedited), `exact_match` (what `eval.py` says), `correct` (the final grade), `grading` (how the grade was reached) and `grader_note`.

`run_models.py` is the script that sent the questions. GPT Chat Latest is an alias that OpenAI moves to its newest chat model, so a later run may reach a different model.
