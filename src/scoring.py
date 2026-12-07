"""Answer normalisation and scoring for Urdu, Roman Urdu, Arabic and English responses."""

import re
import unicodedata

# Arabic diacritics (harakat), superscript alef and tatweel carry no meaning for matching.
_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")
_ZERO_WIDTH = re.compile(r"[​-‏‪-‮⁦-⁩﻿]")

# Fold Urdu and Arabic letter variants onto one form so that, for example,
# Urdu "مشتری" and Arabic "المشتري" can match the same answer.
_LETTER_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ی": "ي", "ې": "ي", "ے": "ي", "ۓ": "ي", "ئ": "ي",
    "ک": "ك",
    "ہ": "ه", "ھ": "ه", "ة": "ه", "ۃ": "ه",
    "ؤ": "و",
    "٫": ".", "٬": "", "،": ",",
})

# Eastern Arabic (٠-٩) and Persian/Urdu (۰-۹) digits to ASCII.
_DIGITS = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}
_DIGITS.update({ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")})

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")

ARABIC_SCRIPT_LANGS = {"ur", "ar"}
LATIN_SCRIPT_LANGS = {"en", "ur_roman"}


def normalize(text: str) -> str:
    """Lower-case and fold script variants so answers can be compared as text."""
    text = unicodedata.normalize("NFKC", text or "")
    # Drop accent marks such as the macron in "Rūsiya" so it matches "rusiya".
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    text = unicodedata.normalize("NFC", text)
    text = _ZERO_WIDTH.sub("", text)
    text = _DIACRITICS.sub("", text)
    text = text.translate(_DIGITS).translate(_LETTER_MAP).lower()
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)  # 1,200 -> 1200
    return re.sub(r"\s+", " ", text).strip()


def extract_numbers(text: str) -> list[float]:
    return [float(n) for n in _NUMBER.findall(normalize(text))]


def is_correct(response: str, item: dict) -> bool:
    """True if the response contains the gold number or any accepted answer alias.

    This is a lenient, transparent rule: a response that echoes the gold number
    as part of the question can count as correct. Ambiguous cases are listed in
    the scored output so they can be checked by hand.
    """
    norm = normalize(response)
    if item.get("numeric") is not None:
        if float(item["numeric"]) in extract_numbers(response):
            return True
    compact = norm.replace(" ", "")
    for alias in item.get("answers", []):
        a = normalize(alias)
        if a and (a in norm or a.replace(" ", "") in compact):
            return True
    return False


def script_share(text: str) -> dict:
    """Share of letters written in Arabic script, Latin script, or any other script."""
    arabic = latin = other = 0
    for ch in text or "":
        if not ch.isalpha():
            continue
        cp = ord(ch)
        if 0x0600 <= cp <= 0x06FF or 0x0750 <= cp <= 0x077F or 0xFB50 <= cp <= 0xFDFF or 0xFE70 <= cp <= 0xFEFF:
            arabic += 1
        elif unicodedata.name(ch, "").startswith("LATIN"):
            latin += 1
        else:
            other += 1  # e.g. Chinese, Devanagari, Cyrillic
    total = arabic + latin + other
    if total == 0:
        return {"arabic": 0.0, "latin": 0.0, "other": 0.0}
    return {"arabic": arabic / total, "latin": latin / total, "other": other / total}


def on_expected_script(response: str, lang: str) -> bool:
    """Did the model answer in the script the question was asked in?

    An answer with no letters at all (for example just "42") cannot be in the
    wrong script, so it counts as consistent.
    """
    share = script_share(response)
    if share["arabic"] == 0 and share["latin"] == 0 and share["other"] == 0:
        return True
    if lang in ARABIC_SCRIPT_LANGS:
        return share["arabic"] > 0.5
    if lang in LATIN_SCRIPT_LANGS:
        return share["latin"] > 0.5
    raise ValueError(f"unknown language code: {lang}")
