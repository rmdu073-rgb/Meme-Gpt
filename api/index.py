"""
Vercel Python Serverless entrypoint for MemeGPT FastAPI Backend.

Adds ``backend/`` to ``sys.path``, marks runtime as Vercel serverless,
ensures database & seed bootstrap have executed on cold start, and
exports the FastAPI ASGI ``app``.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("VERCEL", "1")

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app, ensure_runtime_initialized  # noqa: E402

# Cold-start safeguard: initialize DB tables & seed data even if the host
# serverless runtime dispatches HTTP scopes before running ASGI lifespan.
ensure_runtime_initialized()

__all__ = ["app"]
