"""Loads dictionary-pipeline's generated data/*.json into in-memory indexes
at startup. No PDF-parsing dependencies live here -- this service only ever
consumes the pipeline's output (see dictionary-pipeline/ and the top-level
project plan)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

FUNCTION_POS_HINTS = ("pronoun", "conjunction", "interjection", "particle", "adverb")


@dataclass
class LanguageIndex:
    entries_by_headword: dict[str, list[dict]] = field(default_factory=dict)
    headwords: list[str] = field(default_factory=list)
    function_words: set[str] = field(default_factory=set)


@dataclass
class DataBundle:
    bemba: LanguageIndex
    nyanja: LanguageIndex
    en_nyanja: dict[str, list[dict]]
    en_bemba: dict[str, list[dict]]
    manifest: dict


def _build_index(entries: list[dict], language: str) -> LanguageIndex:
    by_headword: dict[str, list[dict]] = {}
    for entry in entries:
        by_headword.setdefault(entry["headword"], []).append(entry)

    if language == "bemba":
        function_words = {
            e["headword"]
            for e in entries
            if e.get("part_of_speech")
            and any(hint in e["part_of_speech"].lower() for hint in FUNCTION_POS_HINTS)
        }
    else:
        # Nyanja entries carry no part-of-speech tag (see chewa_parser.py);
        # short headwords are a data-driven proxy for grammatical particles
        # rather than a hand-guessed word list.
        function_words = {hw for hw in by_headword if len(hw) <= 3}

    return LanguageIndex(
        entries_by_headword=by_headword,
        headwords=list(by_headword.keys()),
        function_words=function_words,
    )


def load_all(data_dir: Path) -> DataBundle:
    bemba_entries = json.loads((data_dir / "bemba_en.json").read_text(encoding="utf-8"))
    nyanja_entries = json.loads((data_dir / "nyanja_en.json").read_text(encoding="utf-8"))
    en_nyanja = json.loads((data_dir / "en_nyanja.json").read_text(encoding="utf-8"))
    en_bemba = json.loads((data_dir / "en_bemba.json").read_text(encoding="utf-8"))
    manifest_path = data_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    return DataBundle(
        bemba=_build_index(bemba_entries, "bemba"),
        nyanja=_build_index(nyanja_entries, "nyanja"),
        en_nyanja=en_nyanja,
        en_bemba=en_bemba,
        manifest=manifest,
    )
