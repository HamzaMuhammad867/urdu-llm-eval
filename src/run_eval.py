"""Ask a model every question in every language and save the raw answers.

Works with any OpenAI-compatible endpoint: Ollama, vLLM, LM Studio,
OpenRouter, Together, or the OpenAI API itself.

Example (local Ollama):
    python src/run_eval.py --model qwen2.5:7b --base-url http://localhost:11434/v1
"""

import argparse
import json
import os
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "data" / "questions.jsonl"
RESULTS = ROOT / "results" / "raw"

# The instruction is written in the same language as the question, so the
# prompt never mixes languages.
INSTRUCTIONS = {
    "en": "Answer briefly.",
    "ur": "مختصر جواب دیں۔",
    "ur_roman": "Mukhtasar jawab dein.",
    "ar": "أجب باختصار.",
}
LANGS = list(INSTRUCTIONS)


def load_questions(path: Path = QUESTIONS) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def safe_name(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model)


def already_done(out_path: Path) -> set[tuple[str, str]]:
    if not out_path.exists():
        return set()
    with out_path.open(encoding="utf-8") as f:
        return {(r["id"], r["lang"]) for r in map(json.loads, f) if r.get("response") is not None}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True, help="model name as the endpoint expects it")
    p.add_argument("--base-url", default=os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1"))
    p.add_argument("--api-key-env", default="OPENAI_API_KEY", help="environment variable holding the API key")
    p.add_argument("--langs", nargs="+", default=LANGS, choices=LANGS)
    p.add_argument("--max-tokens", type=int, default=150)
    args = p.parse_args()

    from openai import OpenAI  # imported here so scoring works without the package

    client = OpenAI(base_url=args.base_url, api_key=os.getenv(args.api_key_env, "not-needed-for-local"))
    RESULTS.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS / f"{safe_name(args.model)}.jsonl"
    done = already_done(out_path)

    questions = load_questions()
    todo = [(q, lang) for q in questions for lang in args.langs if (q["id"], lang) not in done]
    print(f"{args.model}: {len(todo)} prompts to run ({len(done)} already saved)")

    with out_path.open("a", encoding="utf-8") as out:
        for i, (q, lang) in enumerate(todo, 1):
            prompt = f"{q['questions'][lang]}\n{INSTRUCTIONS[lang]}"
            try:
                reply = client.chat.completions.create(
                    model=args.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0,
                    max_tokens=args.max_tokens,
                )
                text, error = reply.choices[0].message.content or "", None
            except Exception as exc:  # keep going; failed rows are retried on the next run
                text, error = None, str(exc)
            out.write(json.dumps({
                "model": args.model, "id": q["id"], "lang": lang, "prompt": prompt,
                "response": text, "error": error, "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }, ensure_ascii=False) + "\n")
            out.flush()
            print(f"[{i}/{len(todo)}] {q['id']} {lang}: {'ERROR ' + error if error else text[:60]!r}")


if __name__ == "__main__":
    main()
