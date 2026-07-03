from __future__ import annotations

from dataclasses import dataclass

from rapidfuzz import fuzz, process

from app.config import FUZZY_MAX_CANDIDATES, FUZZY_SCORE_CUTOFF
from app.data_loader import LanguageIndex


@dataclass
class FuzzyCandidate:
    headword: str
    score: float  # 0-100, rapidfuzz scale


def fuzzy_lookup(
    index: LanguageIndex,
    key: str,
    limit: int = FUZZY_MAX_CANDIDATES,
    score_cutoff: float = FUZZY_SCORE_CUTOFF,
) -> list[FuzzyCandidate]:
    if not index.headwords or not key:
        return []
    results = process.extract(
        key, index.headwords, scorer=fuzz.WRatio, limit=limit, score_cutoff=score_cutoff
    )
    return [FuzzyCandidate(headword=match, score=score) for match, score, _ in results]
