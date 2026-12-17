"""The torch-free MiniLM encoder that serves semantic search on Vercel."""

from __future__ import annotations

import math

import pytest

pytest.importorskip("onnxruntime")
pytest.importorskip("tokenizers")

from app.services.onnx_encoder import OnnxSentenceEncoder  # noqa: E402


@pytest.fixture(scope="module")
def encoder():
    if not OnnxSentenceEncoder.available():
        pytest.skip("backend/models/minilm-onnx is missing")
    return OnnxSentenceEncoder()


def _cos(a, b):
    return sum(x * y for x, y in zip(a, b))


def test_vectors_are_384d_and_unit_norm(encoder):
    vectors = encoder.encode(["hello world", "", "a" * 5000])
    assert len(vectors) == 3
    for v in vectors:
        assert len(v) == 384
        assert math.isclose(math.sqrt(sum(x * x for x in v)), 1.0, rel_tol=1e-3)


def test_semantics_are_preserved(encoder):
    fire, calm, flight = encoder.encode([
        "the server is on fire but I am calm",
        "everything is burning and I pretend it is fine",
        "my flight got cancelled at the airport",
    ])
    assert _cos(fire, calm) > _cos(fire, flight) + 0.1


def test_single_and_batch_encoding_agree(encoder):
    single = encoder.encode(["exam tomorrow and I have not studied"])[0]
    batch = encoder.encode(["exam tomorrow and I have not studied", "padding sentence that is longer"])[0]
    assert _cos(single, batch) > 0.999


def test_embedding_service_can_run_on_onnx(monkeypatch):
    from app.services import embedding_service

    monkeypatch.setattr(embedding_service, "_text_model", None)
    assert embedding_service.load_onnx_text_model() is True
    assert embedding_service.text_model_backend() == "onnx"
    vector = embedding_service.embed_text("monday at the office")
    batch = embedding_service.embed_batch(["monday at the office"])
    assert len(vector) == 384 and _cos(vector, batch[0]) > 0.999
