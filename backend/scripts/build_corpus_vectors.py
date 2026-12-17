"""Precompute ONNX MiniLM vectors for every meme in ``data/memes.json``.

The serverless function cannot afford to embed the whole corpus on a cold
start (~20 ms per meme, one row at a time for deterministic output). This
script does it ahead of time and writes::

    backend/models/minilm-onnx/corpus_vectors.npz
        hashes   (N,)       sha1 of embedding_service.build_meme_text(meme)
        vectors  (N, 384)   float32, L2-normalised
        model    ()         sha256 of model.onnx the vectors came from

At runtime ``search_service._load_meme_vectors`` uses a stored vector when the
meme text hash *and* the model hash match, and embeds anything else on the
fly, so a stale file degrades to slower, never to wrong.

Run after changing memes.json or re-exporting the model:
    cd backend
    python scripts/build_corpus_vectors.py
``tests/test_corpus_vectors.py`` fails when the file is out of date.
"""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Seed a throwaway database exactly the way the Vercel cold start does.
_tmp = Path(tempfile.mkdtemp(prefix="memegpt-vectors-"))
os.environ["DATABASE_URL"] = f"sqlite:///{(_tmp / 'build.db').as_posix()}"
os.environ.setdefault("APP_ENV", "development")
os.environ["QDRANT_LOCAL_PATH"] = ""


def main() -> int:
    import numpy as np

    from app.database import SessionLocal, Meme, init_db
    from app.services.embedding_service import build_meme_text
    from app.services.onnx_encoder import DEFAULT_MODEL_DIR, OnnxSentenceEncoder

    init_db()  # creates tables and seeds from data/memes.json
    session = SessionLocal()
    try:
        memes = [row.to_dict() for row in session.query(Meme).all()]
    finally:
        session.close()
    if not memes:
        print("No memes seeded from data/memes.json", file=sys.stderr)
        return 1

    texts = sorted({build_meme_text(m) for m in memes})
    hashes = [hashlib.sha1(t.encode("utf-8")).hexdigest() for t in texts]
    model_sha = hashlib.sha256((DEFAULT_MODEL_DIR / "model.onnx").read_bytes()).hexdigest()
    out = DEFAULT_MODEL_DIR / "corpus_vectors.npz"

    if "--check" in sys.argv:
        if not out.is_file():
            print(f"MISSING {out}")
            return 1
        stored = np.load(out, allow_pickle=False)
        missing = set(hashes) - {str(h) for h in stored["hashes"]}
        if str(stored["model"]) != model_sha:
            print("STALE: corpus_vectors.npz was built from a different model.onnx")
            return 1
        if missing:
            print(f"STALE: {len(missing)} of {len(hashes)} meme texts have no stored vector")
            return 1
        print(f"OK: {len(hashes)} meme texts covered")
        return 0

    vectors = np.asarray(OnnxSentenceEncoder().encode(texts), dtype=np.float32)
    np.savez_compressed(out, hashes=np.asarray(hashes), vectors=vectors, model=np.asarray(model_sha))
    print(f"Wrote {len(hashes)} vectors to {out} ({out.stat().st_size / 1e3:.0f} kB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
