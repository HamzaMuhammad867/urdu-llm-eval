"""Score every saved model run and write a summary table.

    python src/score.py

Reads results/raw/*.jsonl, writes results/summary.md and one
results/scored/<model>.jsonl per model for error analysis.
"""

import json
from collections import defaultdict
from pathlib import Path

from run_eval import LANGS, load_questions
from scoring import is_correct, on_expected_script

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
SCORED = ROOT / "results" / "scored"
SUMMARY = ROOT / "results" / "summary.md"

LANG_NAMES = {"en": "English", "ur": "Urdu", "ur_roman": "Roman Urdu", "ar": "Arabic"}


def latest_rows(path: Path) -> dict[tuple[str, str], dict]:
    """Last successful answer per (question, language); reruns overwrite earlier rows."""
    rows = {}
    with path.open(encoding="utf-8") as f:
        for r in map(json.loads, f):
            if r.get("response") is not None:
                rows[(r["id"], r["lang"])] = r
    return rows


OVERRIDES = ROOT / "results" / "overrides.jsonl"


def load_overrides() -> dict[tuple[str, str, str], dict]:
    """Manual review decisions that replace the automatic score for one answer."""
    if not OVERRIDES.exists():
        return {}
    with OVERRIDES.open(encoding="utf-8") as f:
        return {(o["model"], o["id"], o["lang"]): o for o in map(json.loads, f) if o}


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:.0f}% ({n}/{d})" if d else "–"


def main() -> None:
    questions = {q["id"]: q for q in load_questions()}
    overrides = load_overrides()
    SCORED.mkdir(parents=True, exist_ok=True)
    acc_lines, script_lines = [], []

    for path in sorted(RAW.glob("*.jsonl")):
        rows = latest_rows(path)
        if not rows:
            continue
        model = next(iter(rows.values()))["model"]
        correct, on_script, total = defaultdict(int), defaultdict(int), defaultdict(int)
        with (SCORED / path.name).open("w", encoding="utf-8") as out:
            for (qid, lang), r in sorted(rows.items()):
                ok = is_correct(r["response"], questions[qid])
                review = overrides.get((model, qid, lang))
                if review:
                    ok = review["correct"]
                script_ok = on_expected_script(r["response"], lang)
                total[lang] += 1
                correct[lang] += ok
                on_script[lang] += script_ok
                out.write(json.dumps({**r, "correct": ok, "expected_script": script_ok,
                                      "review_note": review["note"] if review else None}, ensure_ascii=False) + "\n")
        acc_lines.append(f"| {model} | " + " | ".join(pct(correct[l], total[l]) for l in LANGS) + " |")
        script_lines.append(f"| {model} | " + " | ".join(pct(on_script[l], total[l]) for l in LANGS) + " |")

    if not acc_lines:
        print("No results yet. Run src/run_eval.py first.")
        return

    header = "| Model | " + " | ".join(LANG_NAMES[l] for l in LANGS) + " |\n|---|" + "---|" * len(LANGS)
    report = (
        "# Results\n\n"
        "## Accuracy\n\n" + header + "\n" + "\n".join(acc_lines) + "\n\n"
        "## Answered in the same script as the question\n\n" + header + "\n" + "\n".join(script_lines) + "\n\n"
        "Scoring is automatic and lenient (see README), with manual corrections from results/overrides.jsonl. "
        "Check results/scored/ for individual answers.\n"
    )
    SUMMARY.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
