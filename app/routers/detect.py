from fastapi import APIRouter, Request

from app.matching.language_detect import detect_language
from app.schemas import DetectRequest, DetectResponse

router = APIRouter()


@router.post("/detect", response_model=DetectResponse)
def detect(req: DetectRequest, request: Request) -> DetectResponse:
    bundle = request.app.state.bundle
    result = detect_language(bundle, req.text)
    return DetectResponse(
        detected_lang=result.detected_lang, confidence=result.confidence, scores=result.scores
    )
