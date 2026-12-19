"""Vercel full-stack deployment readiness and visual integrity tests."""

import json
import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = REPO_ROOT / "backend"


def test_vercel_json_valid_unified_fullstack():
    vercel_path = REPO_ROOT / "vercel.json"
    assert vercel_path.exists()
    data = json.loads(vercel_path.read_text(encoding="utf-8"))
    assert data["outputDirectory"] == "frontend/dist"
    assert "api/index.py" in data.get("functions", {})
    exclude_files = data["functions"]["api/index.py"].get("excludeFiles", "")
    assert len(exclude_files) <= 256, f"Vercel API rejects excludeFiles > 256 chars (got {len(exclude_files)})"
    destinations = {r["destination"] for r in data.get("rewrites", [])}
    assert "/api/index.py" in destinations
    assert "/index.html" in destinations


def test_vercel_requirements_under_bundle_budget():
    req_path = REPO_ROOT / "requirements.txt"
    assert req_path.exists()
    pkgs = [
        line.strip().lower()
        for line in req_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    joined = "\n".join(pkgs)
    for heavy in ("torch", "transformers", "sentence-transformers", "scikit-learn", "pytesseract", "boto3", "apscheduler"):
        assert heavy not in joined, f"Heavy package {heavy} would exceed Vercel 250MB bundle limit"
    for required in ("fastapi", "sqlalchemy", "psycopg2-binary", "httpx", "python-jose", "onnxruntime", "tokenizers", "numpy"):
        assert required in joined


def test_api_entrypoint_imports_and_serves():
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from api.index import app

    client = TestClient(app)
    for route in ("/api/v1/health", "/api/v1/memes?limit=5", "/api/v1/trending?limit=5", "/sitemap.xml", "/robots.txt"):
        resp = client.get(route)
        assert resp.status_code == 200, f"{route} returned {resp.status_code}: {resp.text}"


def test_vercel_cold_start_auto_seeds_empty_sqlite(tmp_path):
    """Simulate a fresh Vercel cold start with no memegpt.db and VERCEL=1."""
    env = {
        **os.environ,
        "VERCEL": "1",
        "VERCEL_ENV": "preview",
        "VERCEL_URL": "memegpt-preview.vercel.app",
        "APP_ENV": "development",
        "DATABASE_URL": f"sqlite:///{(tmp_path / 'cold.db').as_posix()}",
    }
    code = "\n".join([
        f"import sys; sys.path.insert(0, r'{REPO_ROOT}')",
        "from fastapi.testclient import TestClient",
        "from api.index import app",
        "c = TestClient(app)",
        "h = c.get('/api/v1/health').json()",
        "assert h['memeCount'] >= 145, h",
        "s = c.post('/api/v1/search', json={'query': 'production crashed on Friday', 'limit': 5})",
        "assert s.status_code == 200, s.text",
        "items = s.json().get('results', [])",
        "assert len(items) >= 1",
        "for m in items:",
        "    assert m.get('image_url') and 'cdn.memegpt.com' not in m['image_url'], m",
        "print('COLD_START_OK', h['memeCount'], len(items))",
    ])
    proc = subprocess.run(
        [sys.executable, "-c", code],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr + "\n" + proc.stdout
    assert "COLD_START_OK" in proc.stdout


def test_x_forwarded_proto_https_no_redirect_loop(monkeypatch):
    from app.config import settings
    from app.main import app

    monkeypatch.setattr(settings, "APP_ENV", "production")
    client = TestClient(app, base_url="http://memegpt.vercel.app")
    resp = client.get(
        "/api/v1/health",
        headers={"X-Forwarded-Proto": "https"},
        follow_redirects=False,
    )
    assert resp.status_code == 200


def test_image_analysis_works_without_numpy(monkeypatch):
    import builtins
    from app.services import image_analysis_service

    real_import = builtins.__import__

    def block_numpy(name, *args, **kwargs):
        if name == "numpy":
            raise ImportError("simulated missing numpy on Vercel")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", block_numpy)
    vec = image_analysis_service.create_combined_embedding([0.5] * 384, [0.25] * 512)
    assert len(vec) == 896
    assert abs(sum(x * x for x in vec) - 1.0) < 1e-4


def test_memes_json_has_no_null_or_fake_cdn_urls():
    memes = json.loads((BACKEND_DIR / "data" / "memes.json").read_text(encoding="utf-8"))
    assert len(memes) >= 145
    for m in memes:
        img = m.get("image_url")
        assert img and img.startswith("https://"), f"Missing/invalid image_url on {m.get('name')}"
        assert "cdn.memegpt.com" not in img
        gif = m.get("gif_url")
        if gif:
            assert gif.startswith("https://") and "cdn.memegpt.com" not in gif
