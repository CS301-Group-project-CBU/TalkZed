"""Integration smoke test: boots the real FastAPI app against the actual
generated data/*.json (not the synthetic fixture), exercising all 4
endpoints end-to-end."""
from fastapi.testclient import TestClient

from app.main import app


def test_health():
    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200


def test_translate_bemba_to_english_real_data():
    with TestClient(app) as client:
        r = client.post(
            "/translate", json={"text": "abuka", "source_lang": "bemba", "target_lang": "english"}
        )
        assert r.status_code == 200
        body = r.json()
        assert "cross" in body["translated_text"].lower()
        assert body["bridge_used"] is False


def test_translate_bemba_to_nyanja_bridge_never_leaks_english():
    with TestClient(app) as client:
        r = client.post(
            "/translate", json={"text": "abila", "source_lang": "bemba", "target_lang": "nyanja"}
        )
        assert r.status_code == 200
        body = r.json()
        assert body["bridge_used"] is True
        assert "gloss" not in body
        assert "bridge_gloss" not in body
        assert "english" not in {k.lower() for k in body}


def test_detect_endpoint_real_data():
    with TestClient(app) as client:
        r = client.post("/detect", json={"text": "aba basuma"})
        assert r.status_code == 200
        assert r.json()["detected_lang"] == "bemba"


def test_suggestions_endpoint_real_data():
    with TestClient(app) as client:
        r = client.get("/suggestions", params={"text": "abuk", "lang": "bemba"})
        assert r.status_code == 200
        assert len(r.json()["suggestions"]) > 0


def test_search_endpoint_real_data():
    with TestClient(app) as client:
        r = client.get("/search", params={"q": "abu", "lang": "bemba"})
        assert r.status_code == 200
        assert len(r.json()["results"]) > 0
