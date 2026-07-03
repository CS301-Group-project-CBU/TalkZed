"""Bemba<->Nyanja bridging: <source> word -> English gloss -> inverted
index -> <target> word. The bridging English gloss is never returned to a
caller -- it is used internally for lookup/scoring only (per the project's
locked decision to never surface the intermediate English anywhere in the
UI)."""
from __future__ import annotations

from dataclasses import dataclass

from app.data_loader import DataBundle
from app.matching.confidence import extract_gloss
from app.matching.exact_match import resolve_word
from app.matching.tokenizer import tokenize

BRIDGE_STOPWORDS = {
    "to", "a", "an", "the", "of", "in", "on", "at", "for", "with", "and",
    "or", "is", "are", "be", "as", "that", "this", "etc", "also", "see",
    "someone", "something", "stg", "sth", "used", "by", "from", "your",
    "you", "it", "its",
}


@dataclass
class BridgeResult:
    translated: str
    matched: bool
    is_fuzzy: bool
    score: float | None


def bridge_word(bundle: DataBundle, source_lang: str, target_lang: str, token: str) -> BridgeResult:
    source_index = bundle.bemba if source_lang == "bemba" else bundle.nyanja
    target_inverted = bundle.en_nyanja if target_lang == "nyanja" else bundle.en_bemba

    entries, is_fuzzy, score = resolve_word(source_index, token)
    if not entries or not entries[0].get("senses"):
        return BridgeResult(translated=token, matched=False, is_fuzzy=False, score=None)

    gloss = extract_gloss(entries[0]["senses"][0]["definition_en"])
    gloss_tokens = [t for t in tokenize(gloss) if t not in BRIDGE_STOPWORDS and len(t) > 1]

    tally: dict[str, int] = {}
    display_forms: dict[str, str] = {}
    gloss_lens: dict[str, int] = {}
    for gt in gloss_tokens:
        for cand in target_inverted.get(gt, []):
            hw = cand["headword"]
            tally[hw] = tally.get(hw, 0) + 1
            display_forms.setdefault(hw, cand.get("display_form", hw))
            gloss_lens.setdefault(hw, len(cand["gloss"]))

    if not tally:
        return BridgeResult(translated=token, matched=False, is_fuzzy=is_fuzzy, score=score)

    # prefer the headword whose gloss overlaps the most gloss tokens; break
    # ties by shorter gloss (more likely the primary/direct sense, not a
    # compound one -- see best_inverted_candidate's docstring for the same
    # reasoning applied to single-token lookups).
    best_headword = max(tally.items(), key=lambda kv: (kv[1], -gloss_lens[kv[0]]))[0]
    return BridgeResult(
        translated=display_forms.get(best_headword, best_headword),
        matched=True,
        is_fuzzy=is_fuzzy,
        score=score,
    )
