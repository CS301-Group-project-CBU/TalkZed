"""Curated Bemba<->Nyanja word and phrase pairs used as a high-confidence
pre-check before the dictionary-bridge path. Covers common vocabulary not yet
in the Bemba dictionary (currently letter-A-only).
"""
from __future__ import annotations

# (bemba_form, nyanja_form) — all lowercase; matching is case-insensitive
WORD_PAIRS: list[tuple[str, str]] = [
    ("muli", "muli"),
    ("shani", "bwanji"),
    ("ndili", "ndili"),
    ("bwino", "bwino"),
    ("natotela", "zikomo"),
    ("ee", "inde"),
    ("awe", "ayi"),
    ("amenshi", "madzi"),
    ("ndefwaya", "ndikufuna"),
    ("uli", "uli"),
    ("kwi", "kuti"),
    ("umunandi", "mnzanga"),
    ("indalama", "ndalama"),
    ("ifyakulya", "chakudya"),
    ("umwana", "mwana"),
    ("lelo", "lero"),
    ("mailo", "mawa"),
    ("ishina", "dzina"),
    ("cibusa", "bwenzi"),
    ("bamayo", "amayi"),
    ("batata", "abambo"),
    ("ng'anda", "nyumba"),
    ("cimo", "chimodzi"),
    ("fibili", "ziwiri"),
    ("fitatu", "zitatu"),
    ("fine", "zinai"),
    ("fisano", "zisanu"),
    # people / address forms
    ("mwebantu", "mwebantu"),
    ("bantu", "anthu"),
    ("mwe", "inu"),
    # speech / expression
    ("ndekweba", "ndikudza"),
    # tiredness / difficulty
    ("nanaka", "nalema"),
    ("taka", "lema"),
    # degree / intensifiers
    ("sana", "kwambiri"),
    ("bwino sana", "bwino kwambiri"),
    ("natotela sana", "zikomo kwambiri"),
    # greetings / common phrases
    ("ulishani", "ulibwanji"),
    ("mwashibukeni", "mwadzuka"),
    ("mwabuka", "mwadzuka"),
    ("mwashikileni", "mwasala"),
    ("twasakila", "tiyamike"),
    ("chalo", "dziko"),
    ("ndekweba", "ndikudza"),
    ("lesa", "mulungu"),
    ("fye", "chabe"),
    ("bushe", "kodi"),
    ("nomba", "tsopano"),
    ("panono", "pangono"),
    ("kwati", "ngati"),
    ("nkana", "ndithu"),
    ("ukwai", "eeya"),
    ("icalo", "dziko"),
    ("umuntu", "munthu"),
    ("abantu", "anthu"),
    ("abana", "ana"),
    ("umwine", "mwini"),
    ("imfumu", "mfumu"),
]

_B2N: dict[str, str] = {b: n for b, n in WORD_PAIRS}
_N2B: dict[str, str] = {n: b for b, n in WORD_PAIRS}

# Full phrase overrides — checked before word-by-word substitution
# (bemba_phrase, nyanja_phrase)
PHRASE_PAIRS: list[tuple[str, str]] = [
    ("muli shani", "muli bwanji"),
    ("ndili bwino", "ndili bwino"),
    ("ndefwaya amenshi", "ndikufuna madzi"),
    ("uli kwi", "uli kuti"),
    ("ndefwaya ifyakulya", "ndikufuna chakudya"),
]

# Precompute space-stripped keys for space-insensitive phrase matching
_B2N_PHRASE: dict[str, str] = {}
_N2B_PHRASE: dict[str, str] = {}
for _b, _n in PHRASE_PAIRS:
    _B2N_PHRASE[_b] = _n
    _B2N_PHRASE[_b.replace(" ", "")] = _n   # also index "mulishani" -> "muli bwanji"
    _N2B_PHRASE[_n] = _b
    _N2B_PHRASE[_n.replace(" ", "")] = _b


def lookup_phrase(text: str, source_lang: str, target_lang: str) -> str | None:
    """Return override translation for a full phrase (space-insensitive), or None."""
    key = text.lower().strip()
    key_nospace = key.replace(" ", "")
    if source_lang == "bemba" and target_lang == "nyanja":
        return _B2N_PHRASE.get(key) or _B2N_PHRASE.get(key_nospace)
    if source_lang == "nyanja" and target_lang == "bemba":
        return _N2B_PHRASE.get(key) or _N2B_PHRASE.get(key_nospace)
    return None


def lookup_word(token: str, source_lang: str, target_lang: str) -> str | None:
    """Return override translation for a single token, or None if not found."""
    key = token.lower()
    if source_lang == "bemba" and target_lang == "nyanja":
        return _B2N.get(key)
    if source_lang == "nyanja" and target_lang == "bemba":
        return _N2B.get(key)
    return None


def segment_token(token: str, source_lang: str, target_lang: str) -> list[str] | None:
    """Greedy left-to-right segmentation of a run-together token using the vocab table.

    Returns a list of target-language translations if the token can be fully
    decomposed into known words, or None if any segment is unrecognised.

    Example: "mulishani" (bemba->nyanja) -> ["muli", "shani"] -> ["muli", "bwanji"]
    """
    vocab = _B2N if (source_lang == "bemba" and target_lang == "nyanja") else \
            _N2B if (source_lang == "nyanja" and target_lang == "bemba") else None
    if vocab is None:
        return None

    def _seg(s: str) -> list[str] | None:
        if not s:
            return []
        # Try longest match first so "ndefwaya" beats "n"
        for length in range(len(s), 0, -1):
            prefix = s[:length]
            if prefix in vocab:
                rest = _seg(s[length:])
                if rest is not None:
                    return [vocab[prefix]] + rest
        return None

    return _seg(token.lower())
