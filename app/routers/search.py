from fastapi import APIRouter, Query, Request

from app.matching.tokenizer import normalize
from app.schemas import SearchResponse, SearchResultItem

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
def search(
    request: Request,
    q: str = Query(...),
    lang: str = Query(...),
    limit: int = Query(20, ge=1, le=100),
) -> SearchResponse:
    bundle = request.app.state.bundle
    index = bundle.bemba if lang == "bemba" else bundle.nyanja
    q_norm = normalize(q)

    results: list[SearchResultItem] = []
    for headword, entries in index.entries_by_headword.items():
        if q_norm not in headword:
            continue
        for e in entries:
            gloss = e["senses"][0]["definition_en"] if e.get("senses") else ""
            results.append(
                SearchResultItem(
                    id=e["id"],
                    headword=e["headword"],
                    display_form=e["display_form"],
                    language=e["language"],
                    part_of_speech=e.get("part_of_speech"),
                    gloss=gloss,
                )
            )
        if len(results) >= limit:
            break

    return SearchResponse(results=results[:limit])
