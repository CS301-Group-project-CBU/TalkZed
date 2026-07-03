from app.matching.confidence import best_inverted_candidate, compute_confidence, extract_gloss
from app.matching.exact_match import lookup_exact, resolve_word
from app.matching.fuzzy_match import fuzzy_lookup
from app.matching.language_detect import detect_language
from app.matching.phrase_match import translate_text
from app.matching.tokenizer import normalize, tokenize


def test_tokenize_lowercases_and_splits_on_punctuation():
    assert tokenize("Muli, shani?") == ["muli", "shani"]


def test_extract_gloss_splits_on_first_colon():
    assert extract_gloss("to decide in one's favour: mfumu yamwabila the chief") == "to decide in one's favour"


def test_extract_gloss_returns_full_text_when_no_colon():
    assert extract_gloss("goat.") == "goat."


def test_exact_lookup_hit_and_miss(bundle):
    assert lookup_exact(bundle.bemba, "aba")[0]["display_form"] == "aba"
    assert lookup_exact(bundle.bemba, "nonexistent") == []


def test_fuzzy_lookup_finds_close_typo(bundle):
    candidates = fuzzy_lookup(bundle.bemba, "abuk", score_cutoff=60)
    assert any(c.headword == "abuka" for c in candidates)


def test_resolve_word_prefers_exact_over_fuzzy(bundle):
    entries, is_fuzzy, score = resolve_word(bundle.bemba, "aba")
    assert is_fuzzy is False
    assert entries[0]["headword"] == "aba"


def test_best_inverted_candidate_prefers_direct_gloss_over_compound():
    candidates = [
        {"headword": "mbereko", "gloss": "goat skin or linen cloth used to carry child."},
        {"headword": "mbuzi", "gloss": "goat."},
    ]
    best = best_inverted_candidate(candidates, "goat")
    assert best["headword"] == "mbuzi"


def test_compute_confidence_penalizes_bridge_use():
    direct = compute_confidence(exact_fraction=1.0, avg_fuzzy_score=0, bridge_used=False)
    bridged = compute_confidence(exact_fraction=1.0, avg_fuzzy_score=0, bridge_used=True)
    assert bridged < direct


def test_translate_bemba_to_english_exact_match(bundle):
    result = translate_text(bundle, "aba", "bemba", "english")
    assert "these" in result.translated_text.lower()
    assert result.approx is False
    assert result.confidence > 0


def test_translate_english_to_nyanja_picks_direct_sense(bundle):
    result = translate_text(bundle, "goat", "english", "nyanja")
    assert result.translated_text == "Mbuzi"


def test_translate_unmatched_word_passes_through(bundle):
    result = translate_text(bundle, "zzznotaword", "bemba", "english")
    assert result.approx is True
    assert "zzznotaword" in result.translated_text.lower()


def test_translate_empty_text_returns_empty_result(bundle):
    result = translate_text(bundle, "   ", "bemba", "english")
    assert result.translated_text == ""
    assert result.approx is True


def test_detect_language_picks_bemba_via_function_word(bundle):
    result = detect_language(bundle, "aba")
    assert result.detected_lang == "bemba"


def test_detect_language_returns_unknown_for_unrecognized_text(bundle):
    result = detect_language(bundle, "zzz qqq xyz")
    assert result.detected_lang == "unknown"


def test_normalize_collapses_whitespace():
    assert normalize("  Muli   shani  ") == "muli shani"
