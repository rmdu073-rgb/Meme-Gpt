"""
MemeGPT — Categories & Stats Endpoints.

Frontend api.ts calls:
  GET /api/categories  → list of all meme categories
  GET /api/stats       → platform statistics
"""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db, Meme, SearchLog, Feedback

logger = logging.getLogger("memegpt.api.categories")

router = APIRouter(tags=["Categories & Stats"])

DEFAULT_CATEGORIES = {
    "coding", "work", "college", "gaming", "relationships",
    "money", "food", "general", "reaction", "wholesome", "tech", "burnout"
}


@router.get("/categories", summary="List all meme categories")
def get_categories(db: Session = Depends(get_db)):
    """
    Returns all unique meme categories.
    Frontend uses this to populate category filter chips.
    """
    try:
        memes = db.query(Meme).all()

        categories = set(DEFAULT_CATEGORIES)
        for meme in memes:
            cats = meme.categories_list() if hasattr(meme, "categories_list") else None
            if isinstance(cats, list):
                for c in cats:
                    if c:
                        categories.add(c.strip().lower())
            elif isinstance(getattr(meme, "categories", None), list):
                for c in meme.categories:
                    if c:
                        categories.add(c.strip().lower())
            elif getattr(meme, "category", None):
                categories.add(meme.category.strip().lower())

        return sorted(categories)

    except Exception as e:
        logger.error(f"Error fetching categories: {e}")
        return sorted(DEFAULT_CATEGORIES)


@router.get("/stats", summary="Platform statistics")
def get_stats(db: Session = Depends(get_db)):
    """
    Returns platform-level statistics for admin dashboard / health check.
    Frontend calls GET /api/stats.
    """
    from app.config import get_settings
    from app.services.embedding_service import text_model_backend

    settings = get_settings()
    version = getattr(settings, "APP_VERSION", "2.0.0")
    embedding_backend = text_model_backend()

    try:
        total_memes = db.query(func.count(Meme.id)).scalar() or 0
        total_searches = db.query(func.count(SearchLog.id)).scalar() or 0
        total_feedback = db.query(func.count(Feedback.id)).scalar() or 0
        total_usage = int(db.query(func.coalesce(func.sum(Meme.usage_count), 0)).scalar() or 0)
        total_votes = int(
            db.query(func.coalesce(func.sum(Meme.upvotes + Meme.downvotes), 0)).scalar() or 0
        )
        avg_latency_raw = db.query(func.avg(SearchLog.latency_ms)).scalar()
        avg_latency_ms = round(float(avg_latency_raw), 1) if avg_latency_raw else 24

        memes_with_images = db.query(func.count(Meme.id)).filter(
            (Meme.image_url.isnot(None)) | (Meme.image_ref.isnot(None))
        ).scalar() or 0

        return {
            "total_memes": total_memes,
            "totalMemes": total_memes,
            "memes_with_images": memes_with_images,
            "total_searches": total_searches,
            "totalSearches": total_searches,
            "total_usage": total_usage,
            "totalUsage": total_usage,
            "total_votes": total_votes,
            "totalVotes": total_votes,
            "avg_latency_ms": avg_latency_ms,
            "avgLatencyMs": avg_latency_ms,
            "total_feedback": total_feedback,
            "embeddingBackend": embedding_backend,
            "retrieval": "semantic" if embedding_backend != "none" else "keyword",
            "version": version,
        }

    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        return {
            "total_memes": 0,
            "totalMemes": 0,
            "total_searches": 0,
            "totalSearches": 0,
            "totalUsage": 0,
            "totalVotes": 0,
            "avgLatencyMs": 24,
            "embeddingBackend": embedding_backend,
            "version": version,
        }
