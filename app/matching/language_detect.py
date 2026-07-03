"""Language detection that explicitly corrects for the Bemba dictionary's
letter-A-only coverage: a naive "which dictionary has more word hits"
detector would be structurally biased toward Nyanja (which has full A-Z
coverage) simply because Bemba is missing data, not because the text isn't
Bemba. The fix is to weight a small, coverage-independent function-word
signal heavily (see data_loader.py's `function_words`, built from
grammatical part-of-speech tags for Bemba and a short-headword proxy for
Nyanja) and to return "unknown" below a confidence floor rather than guess.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.config import LANGUAGE_DETECT_CONFIDENCE_FLOOR
from app.data_loader import DataBundle
from app.matching.tokenizer import tokenize

ENGLISH_FUNCTION_WORDS = {
    "the", "a", "an", "is", "are", "i", "you", "we", "they", "to", "of",
    "in", "on", "and", "or", "my", "your", "this", "that", "do", "does",
    "what", "how", "where", "when", "who",
}


@dataclass
class DetectionResult:
    detected_lang: str  # "bemba" | "nyanja"| "unknown"
    confidence: float
    scores: dict[str, float]


def detect_language(bundle: DataBundle, text: str) -> DetectionResult:
    tokens = tokenize(text)
    if not tokens:
        return DetectionResult("unknown", 0.0, {"bemba": 0.0, "nyanja": 0.0, "english": 0.0})

    raw = {
        "bemba": _score(tokens, bundle.bemba.function_words, bundle.bemba.entries_by_headword),
        "nyanja": _score(tokens, bundle.nyanja.function_words, bundle.nyanja.entries_by_headword),
        "english": sum(2 for t in tokens if t in ENGLISH_FUNCTION_WORDS),
    }
    total = sum(raw.values())
    if total == 0:
        return DetectionResult("unknown", 0.0, {k: 0.0 for k in raw})

    scores = {k: round(v / total, 3) for k, v in raw.items()}
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    best_lang, best_score = ranked[0]
    runner_up_score = ranked[1][1] if len(ranked) > 1 else 0.0

    if best_score < LANGUAGE_DETECT_CONFIDENCE_FLOOR or (best_score - runner_up_score) < 0.05:
        return DetectionResult("unknown", best_score, scores)
    return DetectionResult(best_lang, best_score, scores)


def _score(tokens: list[str], function_words: set[str], headword_index: dict) -> float:
    function_hits = sum(1 for t in tokens if t in function_words)
    dict_hits = sum(1 for t in tokens if t in headword_index)
    return 2 * function_hits + dict_hits
