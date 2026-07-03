"""Orchestrates word-by-word translation across all six supported
direction pairs: bemba<->english, nyanja<->english, and bemba<->nyanja (the
latter bridged through an internal, never-exposed English gloss -- see
bridge.py). True multi-word headword/phrase matching is not yet needed by
either source dictionary (neither currently has multi-word headwords), but
each token is still resolved independently so adding idiom-style entries
later requires no change here.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from app.data_loader import DataBundle, LanguageIndex
from app.matching.bridge import bridge_word
from app.matching.confidence import best_inverted_candidate, compute_confidence, extract_gloss
from app.matching.exact_match import resolve_word
from app.matching.phrase_overrides import lookup_phrase, lookup_word, segment_token
from app.matching.tokenizer import tokenize

ENGLISH_SKIP_WORDS = {
    "to", "a", "an", "the", "of", "in", "on", "at", "for", "with", "and",
    "or", "is", "are", "be", "as", "that", "this",
}


@dataclass
class TranslationResult:
    translated_text: str
    confidence: float
    approx: bool
    bridge_used: bool
    alternatives: list[str] = field(default_factory=list)
    matched_entry_ids: list[str] = field(default_factory=list)


def _local_index(bundle: DataBundle, lang: str) -> LanguageIndex:
    return bundle.bemba if lang == "bemba" else bundle.nyanja


def _capitalize(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text


def translate_text(
    bundle: DataBundle, text: str, source_lang: str, target_lang: str
) -> TranslationResult:
    text = text.strip()
    tokens = tokenize(text)
    if not text or not tokens:
        return TranslationResult(translated_text="", confidence=0.0, approx=True, bridge_used=False)

    is_cross_lect = (
        source_lang in ("bemba", "nyanja")
        and target_lang in ("bemba", "nyanja")
        and source_lang != target_lang
    )

    # Phase 0: full-phrase override for Bemba<->Nyanja (checked before bridge/dict)
    if is_cross_lect:
        phrase_hit = lookup_phrase(text, source_lang, target_lang)
        if phrase_hit is not None:
            return TranslationResult(
                translated_text=_capitalize(phrase_hit),
                confidence=1.0,
                approx=False,
                bridge_used=False,
            )

    translated_tokens: list[str] = []
    matched_entry_ids: list[str] = []
    exact_count = 0
    fuzzy_scores: list[float] = []
    any_unmatched = False
    actual_bridge_used = False  # True only if bridge_word() was actually called

    if is_cross_lect:
        for tok in tokens:
            # Check curated override table before the dictionary bridge
            override = lookup_word(tok, source_lang, target_lang)
            if override is not None:
                translated_tokens.append(override)
                exact_count += 1
                continue
            # Try to segment run-together tokens (e.g. "mulishani" -> ["muli","bwanji"])
            segments = segment_token(tok, source_lang, target_lang)
            if segments is not None:
                translated_tokens.extend(segments)
                exact_count += len(segments)
                continue
            # Fall through to dictionary bridge for unknown tokens
            actual_bridge_used = True
            result = bridge_word(bundle, source_lang, target_lang, tok)
            translated_tokens.append(result.translated)
            if result.matched:
                if result.is_fuzzy and result.score:
                    fuzzy_scores.append(result.score)
                else:
                    exact_count += 1
            else:
                any_unmatched = True

    elif target_lang == "english" and source_lang in ("bemba", "nyanja"):
        source_index = _local_index(bundle, source_lang)
        for tok in tokens:
            entries, is_fuzzy, score = resolve_word(source_index, tok)
            if entries and entries[0].get("senses"):
                gloss = extract_gloss(entries[0]["senses"][0]["definition_en"])
                translated_tokens.append(gloss)
                matched_entry_ids.append(entries[0]["id"])
                if is_fuzzy and score:
                    fuzzy_scores.append(score)
                else:
                    exact_count += 1
            else:
                translated_tokens.append(tok)
                any_unmatched = True

    elif source_lang == "english" and target_lang in ("bemba", "nyanja"):
        target_inverted = bundle.en_nyanja if target_lang == "nyanja" else bundle.en_bemba
        for tok in tokens:
            if tok in ENGLISH_SKIP_WORDS:
                translated_tokens.append(tok)
                continue
            best = best_inverted_candidate(target_inverted.get(tok, []), tok)
            if best:
                translated_tokens.append(best.get("display_form") or best["headword"])
                matched_entry_ids.append(best["entry_id"])
                exact_count += 1
            else:
                translated_tokens.append(tok)
                any_unmatched = True

    else:
        # same-language pass-through (or an unsupported pair) -- nothing to translate
        translated_tokens = list(tokens)
        any_unmatched = True

    translated_text = _capitalize(" ".join(translated_tokens))
    exact_fraction = exact_count / len(tokens)
    avg_fuzzy = sum(fuzzy_scores) / len(fuzzy_scores) if fuzzy_scores else 0.0
    confidence = compute_confidence(exact_fraction, avg_fuzzy, actual_bridge_used)
    approx = any_unmatched or bool(fuzzy_scores) or actual_bridge_used

    return TranslationResult(
        translated_text=translated_text,
        confidence=confidence,
        approx=approx,
        bridge_used=actual_bridge_used,
        matched_entry_ids=matched_entry_ids,
    )
