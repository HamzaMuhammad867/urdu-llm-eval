# urdu-llm-eval

**How well do open LLMs answer simple questions in Urdu, Roman Urdu and Arabic, compared with English?**

Chatbots that work well in English often give confident but wrong answers when users write in Urdu or Arabic, or in Roman Urdu, the Latin-script Urdu that most Pakistanis actually type. This project measures that gap on a small, controlled question set.

> **Status:** work in progress. First model evaluated; more models coming. Full tables in [`results/summary.md`](results/summary.md).

## First results: Qwen2.5 7B

Same 30 questions, same model, temperature 0. Every answer was checked by hand; one automatic score was corrected (see [`results/overrides.jsonl`](results/overrides.jsonl)).

| Language | Accuracy |
|---|---|
| English | **97%** (29/30) |
| Arabic | **93%** (28/30) |
| Urdu | **70%** (21/30) |
| Roman Urdu | **50%** (15/30) |

**What stands out**

- **Roman Urdu loses nearly half the accuracy of English**, even though it is how most Urdu speakers type in chat apps. Arabic, by contrast, is almost on par with English.
- **The model misreads words, not just facts.** Asked *"Pakistan ka darul hukoomat kya hai?"* ("What is the capital of Pakistan?"), it explained Pakistan's system of government. It made the same mistake for Saudi Arabia. In English, Arabic and Urdu script it answered both correctly.
- **Simple arithmetic breaks in Urdu.** The 25% discount on 200 dirhams came out as 160 in Urdu and 250 in Roman Urdu (150 in English and Arabic); 15 + 27 came out as 405 in Roman Urdu.
- **Language drift:** one Urdu question about the world's highest mountain was answered entirely in Chinese.
- **Knowledge can be language-specific in the other direction too.** Only the Urdu prompt correctly named Allama Iqbal as the author of *Bang-e-Dra*; the English, Arabic and Roman Urdu prompts each named a different, wrong poet.

These are early results from one small model on 30 questions with a single run, so they show a pattern rather than a precise measurement. The next step is to run more models and enlarge the question set.

## Design

- **30 questions, each asked in four parallel forms:** English, Urdu (Nastaliq script), Roman Urdu and Arabic. Because the content is identical, any drop in accuracy comes from the language, not the question.
- **Categories:** general knowledge, geography, science, arithmetic, culture, and customer-support style word problems (discounts, delivery days, hotel bills).
- **Two measurements per answer:**
  1. **Accuracy:** does the answer contain the correct result?
  2. **Script consistency:** does the model reply in the same script as the question, or switch to English?
- **Same-language prompts:** the "answer briefly" instruction is written in the question's own language, so prompts never mix languages.

## Scoring

Scoring is automatic and deliberately simple, so it is easy to audit:

- Text is normalised before matching: Arabic diacritics are removed, Urdu and Arabic letter variants are folded together (ی/ي, ک/ك, ہ/ة), and Eastern Arabic and Urdu digits become ASCII digits.
- **Numeric questions** are correct if the gold number appears in the answer.
- **Text questions** are correct if any accepted answer appears, in any of the four languages.
- **Script consistency** checks whether most letters are in the expected script.

Manual review decisions live in `results/overrides.jsonl` and are applied on top of the automatic score.

Limitations: the rule is lenient. An answer that repeats the gold number while reasoning can count as correct, and an Urdu question answered in Arabic still passes the script check. Every individual answer is saved in `results/scored/` for manual review.

## Run it

You need Python 3.10+ and any OpenAI-compatible endpoint. The easiest is [Ollama](https://ollama.com) running locally.

```bash
pip install -r requirements.txt

# 1. Pull a model and ask all 120 prompts (30 questions × 4 languages)
ollama pull qwen2.5:7b
python src/run_eval.py --model qwen2.5:7b --base-url http://localhost:11434/v1

# 2. Score every saved run and write results/summary.md
python src/score.py

# Tests
python -m pytest -q
```

Runs resume automatically: rerunning `run_eval.py` only asks the prompts that are missing or failed.

## Project layout

```
data/questions.jsonl   question set: 30 items × 4 languages, with accepted answers
src/run_eval.py        sends every prompt to a model and saves raw answers
src/scoring.py         normalisation, answer matching and script detection
src/score.py           builds results/summary.md and per-answer scored files
tests/                 unit tests for the scoring rules and the dataset
```

## Next steps

- Run a range of open models (for example Qwen, Llama, Gemma and multilingual models such as Aya) and publish the comparison.
- Separate "answered in Arabic script" from "answered in the right language" for Urdu.
- Add code-mixed prompts (English + Urdu in one sentence), the way people really message customer-support bots.
- Replace substring matching with a validated LLM judge for longer answers, and grow the question set beyond 30 items.

## Author

Hamza Jamil · [LinkedIn](https://www.linkedin.com/in/mhamza867) · MIT License
