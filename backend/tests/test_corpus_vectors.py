"""The shipped corpus vectors must match data/memes.json and the ONNX model.

If this fails, run ``python scripts/build_corpus_vectors.py`` from ``backend/``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("onnxruntime")
pytest.importorskip("tokenizers")

BACKEND_DIR = Path(__file__).resolve().parent.parent


def test_corpus_vectors_cover_every_meme():
    env = {k: v for k, v in os.environ.items() if k not in {"DATABASE_URL", "APP_ENV"}}
    result = subprocess.run(
        [sys.executable, "scripts/build_corpus_vectors.py", "--check"],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stdout + result.stderr
