# urdu-llm-eval

**How well do open LLMs answer simple questions in Urdu, Roman Urdu and Arabic, compared with English?**

Chatbots that work well in English often give confident but wrong answers when users write in Urdu or Arabic, or in Roman Urdu, the Latin-script Urdu that most Pakistanis actually type. This project measures that gap on a small, controlled question set.

> **Status:** work in progress. Three models evaluated; more coming. Full tables in [`results/summary.md`](results/summary.md).

## First results

Same 30 questions in four languages, temperature 0, one run per model. Every answer was checked by hand: missed spellings were added to the answer list, and two answers were corrected manually (see [`results/overrides.jsonl`](results/overrides.jsonl)).

| Model | English | Arabic | Urdu | Roman Urdu |
|---|---|---|---|---|
| Gemma 2 9B | 97% | 93% | 97% | **60%** |
| Llama 3.1 8B | 97% | 90% | 87% | **80%** |
| Qwen2.5 7B | 97% | 93% | 70% | **50%** |

**What stands out**

- **Roman Urdu is the weakest language for every model**, even though it is how most Urdu speakers type in chat apps. All three models score 97% in English, but 50–80% in Roman Urdu.
- **Urdu script and Roman Urdu are different problems.** Gemma is near-perfect in Urdu script (97%) yet drops to 60% when the same questions are typed in Latin letters.
- **The best model depends on the language.** Gemma leads in Urdu script, Llama leads clearly in Roman Urdu, and Qwen and Gemma tie in Arabic. A team choosing a model on English benchmarks alone would not see any of this.
- **Models misread words, not just facts.** Asked *"Pakistan ka darul hukoomat kya hai?"* ("What is the capital of Pakistan?"), Qwen explained Pakistan's system of government, and did the same for Saudi Arabia. Gemma made the same mistake, answering "federal republic" for the UAE and "monarchy" for Saudi Arabia. Both answered correctly in English, Arabic and Urdu script.
- **Roman Urdu input can get Hindi output.** Gemma answered four Roman Urdu questions entirely in Hindi Devanagari script (for example *पाकिस्तानी रुपया*), which most Pakistani readers cannot read.
- **Simple arithmetic breaks in Urdu.** For a 25% discount on 200 dirhams, Qwen answered 160 in Urdu and 250 in Roman Urdu, and Llama gave the discount (50) instead of the final price in Roman Urdu. Both answered 150 in English. Llama also "divided" 100 by 4 in Roman Urdu by subtracting 4 repeatedly.
- **Roman Urdu drifts into Hindi.** Both models answered the "opposite of north" question with Hindi words (*dakshin*, *uttar*) rather than Urdu (*junoob*). Llama's *dakshin* means south and is counted as correct.
- **Language drift:** one Qwen answer to an Urdu question came back entirely in Chinese.
- **Cultural knowledge is fragile.** *Bang-e-Dra* is by Allama Iqbal. Qwen and Gemma named him only when asked in Urdu script; in English, Arabic and Roman Urdu they named Faiz, Mir, Nizar Qabbani and others. Llama got it wrong in all four languages.

These are early results from three small models on 30 questions with a single run, so they show a pattern rather than a precise measurement. Next: more models and a larger question set.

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

An answer written in a script the reader cannot be expected to read counts as wrong, even if its content is right: for example a Chinese reply to an Urdu question, or a Hindi Devanagari reply to a Roman Urdu question.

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
