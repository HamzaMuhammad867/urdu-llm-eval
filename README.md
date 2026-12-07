# urdu-llm-eval

**How well do open LLMs answer simple questions in Urdu, Roman Urdu and Arabic, compared with English?**

Chatbots that work well in English often give confident but wrong answers when users write in Urdu or Arabic, or in Roman Urdu, the Latin-script Urdu that most Pakistanis actually type. This project measures that gap on a small, controlled question set.

> **Status:** work in progress. Two models evaluated; more coming. Full tables in [`results/summary.md`](results/summary.md).

## First results

Same 30 questions in four languages, temperature 0, one run per model. Every answer was checked by hand: missed spellings were added to the answer list, and one contradictory answer was marked wrong (see [`results/overrides.jsonl`](results/overrides.jsonl)).

| Model | English | Arabic | Urdu | Roman Urdu |
|---|---|---|---|---|
| Llama 3.1 8B | 97% | 90% | 87% | **80%** |
| Qwen2.5 7B | 97% | 93% | 70% | **50%** |

**What stands out**

- **Roman Urdu is the weakest language for both models**, even though it is how most Urdu speakers type in chat apps. The gap to English is 17 points for Llama and 47 points for Qwen.
- **The best model depends on the language.** Qwen is slightly better in Arabic, but Llama is far better in Urdu and Roman Urdu. A team choosing a model on English benchmarks alone would not see this.
- **Models misread words, not just facts.** Asked *"Pakistan ka darul hukoomat kya hai?"* ("What is the capital of Pakistan?"), Qwen explained Pakistan's system of government, and did the same for Saudi Arabia. It answered both correctly in English, Arabic and Urdu script.
- **Simple arithmetic breaks in Urdu.** For a 25% discount on 200 dirhams, Qwen answered 160 in Urdu and 250 in Roman Urdu, and Llama gave the discount (50) instead of the final price in Roman Urdu. Both answered 150 in English. Llama also "divided" 100 by 4 in Roman Urdu by subtracting 4 repeatedly.
- **Roman Urdu drifts into Hindi.** Both models answered the "opposite of north" question with Hindi words (*dakshin*, *uttar*) rather than Urdu (*junoob*). Llama's *dakshin* means south and is counted as correct.
- **Language drift:** one Qwen answer to an Urdu question came back entirely in Chinese.
- **Cultural knowledge is fragile.** Only Qwen's Urdu answer correctly named Allama Iqbal as the author of *Bang-e-Dra*. Every other prompt, in both models and all four languages, named a wrong poet or said it did not know.

These are early results from two small models on 30 questions with a single run, so they show a pattern rather than a precise measurement. Next: more models and a larger question set.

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
