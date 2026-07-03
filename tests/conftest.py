"""A small, hand-written DataBundle fixture -- independent of the real
generated data/*.json so these tests stay fast and stable regardless of
dictionary content changes."""
import pytest

from app.data_loader import DataBundle, _build_index


def _entry(headword, display_form, language, pos, senses, entry_id=None):
    return {
        "id": entry_id or f"{language}-{headword}",
        "headword": headword,
        "display_form": display_form,
        "language": language,
        "part_of_speech": pos,
        "is_verb_stem": False,
        "senses": [{"sense_number": i + 1, "definition_en": s, "examples": []} for i, s in enumerate(senses)],
        "cross_references": [],
        "source_file": "test.pdf",
        "source_page": 1,
        "parse_confidence": "high",
        "raw_text": "",
    }


BEMBA_ENTRIES = [
    _entry("abuka", "-abuka", "bemba", "verb transitive", ["to cross like a river: example here"]),
    _entry("aba", "aba", "bemba", "pronoun", ["these, prefix of class mu-ba"]),
    _entry("abila", "-abila", "bemba", "verb transitive", ["to decide in one's favour: example"]),
]

NYANJA_ENTRIES = [
    _entry("mbuzi", "Mbuzi", "nyanja", None, ["goat."]),
    _entry("mbereko", "Mbereko", "nyanja", None, ["goat skin or linen cloth used to carry child."]),
    _entry("bwino", "Bwino", "nyanja", None, ["fine, well."]),
    _entry("e", "E", "nyanja", None, ["yes."]),
    _entry("weluza", "Weluza", "nyanja", None, ["to decide a case, to judge favourably."]),
]

EN_NYANJA = {
    "goat": [
        {"headword": "mbereko", "display_form": "Mbereko", "entry_id": "nyanja-mbereko",
         "gloss": "goat skin or linen cloth used to carry child."},
        {"headword": "mbuzi", "display_form": "Mbuzi", "entry_id": "nyanja-mbuzi", "gloss": "goat."},
    ],
    "decide": [
        {"headword": "weluza", "display_form": "Weluza", "entry_id": "nyanja-weluza",
         "gloss": "to decide a case, to judge favourably."},
    ],
    "favour": [
        {"headword": "weluza", "display_form": "Weluza", "entry_id": "nyanja-weluza",
         "gloss": "to decide a case, to judge favourably."},
    ],
}

EN_BEMBA: dict[str, list[dict]] = {}  # intentionally empty: exercises the bridge-miss path


@pytest.fixture
def bundle() -> DataBundle:
    return DataBundle(
        bemba=_build_index(BEMBA_ENTRIES, "bemba"),
        nyanja=_build_index(NYANJA_ENTRIES, "nyanja"),
        en_nyanja=EN_NYANJA,
        en_bemba=EN_BEMBA,
        manifest={},
    )
