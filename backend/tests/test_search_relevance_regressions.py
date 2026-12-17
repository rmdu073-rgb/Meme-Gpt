"""Regression tests for the relevance defects in GAP-REPORT-2026-12-17.md.

G1  A ``gif`` format preference hard-filtered the corpus, so every query
    returned the same handful of GIF memes regardless of meaning.
G2  The suite bootstrapped the developer's on-disk Qdrant index with fixtures.
    Plus: near-duplicate memes in one result list, emotion always "relatable",
    and rerank silently capping results at 5.
"""

from __future__ import annotations

import pytest

from app.config import settings
from app.services import rerank_service, search_service

QUERY_EXPECTATIONS = [
    ("my flight got cancelled at the airport", "Cancelled Flight Rage"),
    ("monday morning at the office again, so tired", "Monday Blues"),
    ("everything is on fire and I pretend it is fine", "This Is Fine Fire"),
    ("I just got promoted at my job", "Promotion Celebration"),
    ("surprised by an obvious consequence", "Surprised Pikachu"),
]


def _top_name(client, query: str, **extra) -> str:
    response = client.post("/api/v1/search", json={"query": query, "limit": 3, **extra})
    assert response.status_code == 200, response.text
    results = response.json()["results"]
    assert results, f"no results for {query!r}"
    return results[0]["name"]


@pytest.mark.parametrize("query,expected", QUERY_EXPECTATIONS)
def test_default_search_ranks_the_matching_meme_first(client, query, expected):
    assert _top_name(client, query) == expected


@pytest.mark.parametrize("query,expected", QUERY_EXPECTATIONS[:3])
def test_gif_preference_does_not_exclude_static_memes(client, query, expected):
    # No fixture meme has a GIF. A hard format filter returned nothing relevant.
    assert _top_name(client, query, format_preference="gif") == expected


def test_different_queries_return_different_memes(client):
    tops = {_top_name(client, q) for q, _ in QUERY_EXPECTATIONS}
    assert len(tops) == len(QUERY_EXPECTATIONS)


def test_search_endpoint_defaults_format_to_any(client, monkeypatch):
    captured = {}

    async def fake_recommend(**kwargs):
        captured.update(kwargs)
        return {"results": [], "emotion": {"primary": "joy"}, "latencyMs": 1}

    import app.services.recommendation_service as rec
    monkeypatch.setattr(rec, "recommend", fake_recommend)
    response = client.post("/api/v1/search", json={"query": "anything at all", "limit": 3})
    assert response.status_code == 200
    assert captured["format_pref"] == "any"


def test_detected_emotion_comes_from_the_classifier(client, monkeypatch):
    async def fake_recommend(**kwargs):
        return {"results": [], "emotion": {"primary": "sadness"}, "latencyMs": 1}

    import app.services.recommendation_service as rec
    monkeypatch.setattr(rec, "recommend", fake_recommend)
    body = client.post("/api/v1/search", json={"query": "exam tomorrow", "limit": 3}).json()
    assert body.get("detected_emotion") == "sadness"


def test_deduplicate_drops_name_variants_of_the_same_meme():
    ranked = [
        {"meme": {"name": "Surprised Pikachu Face"}},
        {"meme": {"name": "Surprised Pikachu"}},
        {"meme": {"name": "One Does Not Simply Walk Into Mordor"}},
        {"meme": {"name": "One Does Not Simply"}},
        {"meme": {"name": "Drake"}},
        {"meme": {"name": "Drake Hotline Bling"}},  # single-word names never merge
    ]
    names = [r["meme"]["name"] for r in rerank_service._deduplicate(ranked)]
    assert names == [
        "Surprised Pikachu Face",
        "One Does Not Simply Walk Into Mordor",
        "Drake",
        "Drake Hotline Bling",
    ]


def test_search_respects_limits_above_five(client):
    response = client.post("/api/v1/search", json={"query": "work office week", "limit": 8})
    assert response.status_code == 200
    assert len(response.json()["results"]) == 8


def test_suite_never_points_at_the_on_disk_qdrant_index():
    assert settings.QDRANT_LOCAL_PATH == ""
    assert search_service.get_qdrant_client() is None


def test_batch_cosine_matches_scalar_cosine():
    vectors = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [1.0, 1.0, 0.0], [0.0, 0.0, 0.0]]
    query = [1.0, 0.5, 0.0]
    batch = search_service._batch_cosine(query, vectors)
    scalar = [search_service._cosine_similarity(query, v) for v in vectors]
    assert batch == pytest.approx(scalar, abs=1e-6)


def test_health_reports_retrieval_mode(client):
    body = client.get("/health").json()
    assert body["embeddingBackend"] in {"sentence-transformers", "onnx", "none"}
    assert body["retrieval"] in {"vector", "semantic", "keyword"}
