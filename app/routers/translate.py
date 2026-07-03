from fastapi import APIRouter, Request

from app.matching.language_detect import detect_language
from app.matching.phrase_match import translate_text
from app.schemas import TranslateRequest, TranslateResponse

router = APIRouter()


@router.post("/translate", response_model=TranslateResponse)
def translate(req: TranslateRequest, request: Request) -> TranslateResponse:
    bundle = request.app.state.bundle

    source_lang = req.source_lang
    if source_lang == "auto":
        detection = detect_language(bundle, req.text)
        source_lang = detection.detected_lang if detection.detected_lang != "unknown" else "english"

    result = translate_text(bundle, req.text, source_lang, req.target_lang)

    return TranslateResponse(
        translated_text=result.translated_text,
        source_lang_resolved=source_lang,
        confidence=result.confidence,
        approx=result.approx,
        bridge_used=result.bridge_used,
        alternatives=result.alternatives,
        matched_entry_ids=result.matched_entry_ids,
    )
