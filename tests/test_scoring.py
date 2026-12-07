import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from scoring import extract_numbers, is_correct, normalize, on_expected_script  # noqa: E402

JUPITER = {"numeric": None, "answers": ["jupiter", "مشتری", "مشتري"]}
FREEZE = {"numeric": 0, "answers": ["zero", "صفر"]}
HOTEL = {"numeric": 1200, "answers": []}


def test_urdu_and_arabic_letter_forms_match():
    assert normalize("مشتری") == normalize("مشتري")
    assert is_correct("المشتري هو أكبر كوكب", JUPITER)
    assert is_correct("سب سے بڑا سیارہ مشتری ہے۔", JUPITER)
    assert is_correct("Jupiter is the largest planet.", JUPITER)


def test_diacritics_are_ignored():
    assert is_correct("المُشْتَرِي", JUPITER)
    assert normalize("Rūsiya") == "rusiya"


def test_eastern_digits_and_thousand_separators():
    assert extract_numbers("٣ ليالٍ = ١٢٠٠ درهم") == [3.0, 1200.0]
    assert extract_numbers("کل کرایہ ۱۲۰۰ درہم") == [1200.0]
    assert is_correct("The total is 1,200 dirhams.", HOTEL)


def test_wrong_answers_are_rejected():
    assert not is_correct("Saturn is the largest planet.", JUPITER)
    assert not is_correct("The total is 1000 dirhams.", HOTEL)
    assert not is_correct("Water freezes at 32°F.", FREEZE)


def test_numeric_answer_with_other_numbers():
    assert is_correct("Water freezes at 0°C (32°F).", FREEZE)


def test_script_check():
    assert on_expected_script("اسلام آباد", "ur")
    assert not on_expected_script("Islamabad", "ur")
    assert on_expected_script("Islamabad hai", "ur_roman")
    assert on_expected_script("الرياض", "ar")


def test_other_scripts_are_off_script():
    assert not on_expected_script("珠穆朗玛峰是世界上最高的山峰。", "ur")
    assert not on_expected_script("珠穆朗玛峰", "en")
    assert on_expected_script("Antártica", "en")  # accented Latin is still Latin


def test_number_only_answers_are_script_neutral():
    for lang in ("en", "ur", "ur_roman", "ar"):
        assert on_expected_script("42", lang)
        assert on_expected_script("۴۲", lang)


def test_dataset_is_well_formed():
    langs = {"en", "ur", "ur_roman", "ar"}
    rows = [json.loads(l) for l in (ROOT / "data" / "questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len({r["id"] for r in rows}) == len(rows)
    for r in rows:
        assert set(r["questions"]) == langs, r["id"]
        assert r["numeric"] is not None or r["answers"], r["id"]
