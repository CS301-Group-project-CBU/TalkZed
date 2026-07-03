from fastapi import APIRouter, Query, Request

from app.matching.confidence import extract_gloss
from app.matching.fuzzy_match import fuzzy_lookup
from app.matching.tokenizer import normalize
from app.schemas import SuggestionItem, SuggestionsResponse

router = APIRouter()


@router.get("/suggestions", response_model=SuggestionsResponse)
def suggestions(
    request: Request,
    text: str = Query(...),
    lang: str = Query(...),
    limit: int = Query(5, ge=1, le=20),
) -> SuggestionsResponse:
    bundle = request.app.state.bundle
    index = bundle.bemba if lang == "bemba" else bundle.nyanja

    candidates = fuzzy_lookup(index, normalize(text), limit=limit, score_cutoff=50.0)
    items = []
    for c in candidates:
        entries = index.entries_by_headword.get(c.headword, [])
        gloss = ""
        if entries and entries[0].get("senses"):
            gloss = extract_gloss(entries[0]["senses"][0]["definition_en"])
        items.append(SuggestionItem(headword=c.headword, language=lang, gloss=gloss))

    return SuggestionsResponse(suggestions=items)
