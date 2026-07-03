from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

Lang = Literal["bemba", "nyanja", "english"]
LangOrAuto = Literal["bemba", "nyanja", "english", "auto"]


class TranslateRequest(BaseModel):
    text: str
    source_lang: LangOrAuto
    target_lang: Lang


class TranslateResponse(BaseModel):
    translated_text: str
    source_lang_resolved: Lang
    confidence: float
    approx: bool
    bridge_used: bool
    alternatives: list[str] = []
    matched_entry_ids: list[str] = []


class DetectRequest(BaseModel):
    text: str


class DetectResponse(BaseModel):
    detected_lang: str
    confidence: float
    scores: dict[str, float]


class SuggestionItem(BaseModel):
    headword: str
    language: str
    gloss: str


class SuggestionsResponse(BaseModel):
    suggestions: list[SuggestionItem]


class SearchResultItem(BaseModel):
    id: str
    headword: str
    display_form: str
    language: str
    part_of_speech: str | None
    gloss: str


class SearchResponse(BaseModel):
    results: list[SearchResultItem]
