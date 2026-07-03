"""Gloss extraction and confidence scoring shared across the matching
pipeline.

Bemba sense text is a best-effort raw block that mixes the English gloss
with an inline Bemba example and ITS translation (an accepted tradeoff from
the dictionary-pipeline -- see dictionary-pipeline/pipeline/parsers/bemba_parser.py).
The print convention is consistently "<english gloss>: <bemba example>
<english translation of example>", so splitting on the first colon recovers
a usable English-only gloss for matching/bridging purposes. Nyanja senses
are already clean English glosses and rarely contain a colon, so the split
is a safe no-op there.
"""
from __future__ import annotations


def extract_gloss(definition_en: str) -> str:
    if ":" in definition_en:
        return definition_en.split(":", 1)[0].strip()
    return definition_en.strip()


def best_inverted_candidate(candidates: list[dict], token: str) -> dict | None:
    """Picks the most relevant candidate for `token` from a list of inverted-
    index entries (each with a `gloss`). Insertion order alone is not a
    useful signal here -- e.g. for the query "goat", `Mbereko` ("goat skin
    or linen cloth used to carry child.") and `Mbuzi` ("goat.") can both
    appear, and the dictionary's natural ordering happens to put the
    compound/secondary sense first. A candidate whose gloss reduces to
    exactly the query token (its primary, most direct sense) is preferred
    over one where the token is merely *part of* a longer gloss; shorter
    glosses are preferred as a tiebreaker since they tend to be the more
    primary/concise sense.
    """
    if not candidates:
        return None

    def score(c: dict) -> tuple[int, int]:
        gloss_norm = c["gloss"].strip().lower().rstrip(".")
        exact = 1 if gloss_norm == token else 0
        return (exact, -len(gloss_norm))

    return max(candidates, key=score)


def compute_confidence(
    exact_fraction: float, avg_fuzzy_score: float, bridge_used: bool
) -> float:
    """exact_fraction: share of words resolved via exact match (0-1).
    avg_fuzzy_score: average rapidfuzz score (0-100) of fuzzy-matched words,
    0 if none were fuzzy-matched."""
    base = 0.6 * exact_fraction + 0.4 * (avg_fuzzy_score / 100 if avg_fuzzy_score else 0)
    if bridge_used:
        base *= 0.75
    return round(min(max(base, 0.0), 1.0), 3)
