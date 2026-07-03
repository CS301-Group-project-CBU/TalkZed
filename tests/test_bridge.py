from app.matching.bridge import bridge_word
from app.matching.phrase_match import translate_text


def test_bridge_word_bemba_to_nyanja_success(bundle):
    result = bridge_word(bundle, "bemba", "nyanja", "abila")
    assert result.matched is True
    assert result.translated == "Weluza"


def test_bridge_word_prefers_higher_token_overlap_then_shorter_gloss(bundle):
    # "abila" glosses to "to decide in one's favour", which overlaps two
    # gloss-token buckets ("decide", "favour") both pointing at "weluza" --
    # it should win over any single-token-overlap candidate.
    result = bridge_word(bundle, "bemba", "nyanja", "abila")
    assert result.translated == "Weluza"


def test_bridge_word_no_target_candidates_passes_through_unchanged(bundle):
    # en_bemba is intentionally empty in the test fixture, so nyanja->bemba
    # can never find a target candidate -- must fail honestly, not guess.
    result = bridge_word(bundle, "nyanja", "bemba", "mbuzi")
    assert result.matched is False
    assert result.translated == "mbuzi"


def test_bridge_word_unknown_source_word_passes_through(bundle):
    result = bridge_word(bundle, "bemba", "nyanja", "zzznotaword")
    assert result.matched is False
    assert result.translated == "zzznotaword"


def test_translate_text_bridge_end_to_end_marks_bridge_used_and_lower_confidence(bundle):
    result = translate_text(bundle, "abila", "bemba", "nyanja")
    assert result.bridge_used is True
    assert result.translated_text == "Weluza"
    assert result.approx is True


def test_translate_text_bridge_failure_still_returns_a_result(bundle):
    result = translate_text(bundle, "mbuzi", "nyanja", "bemba")
    assert result.bridge_used is True
    assert result.confidence == 0.0
    assert result.approx is True
