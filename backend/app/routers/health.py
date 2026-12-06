from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from ai_engine.client import LLMClient

from app import models
from app.config import settings
from app.database import get_db
from app.services import runtime

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    database_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        database_ok = False

    try:
        from app.services.recommendation import get_llm

        llm = get_llm()
        llm_available = llm.available
        llm_model = llm.model
    except Exception:
        llm_available = False
        llm_model = settings.gemini_model

    return {
        "status": "ok" if database_ok else "degraded",
        "database": database_ok,
        "database_url": settings.database_url.split("://")[0],
        "tickets": db.query(models.Ticket).count(),
        "faiss_ready": runtime.is_ready(),
        "llm_available": llm_available,
        "llm_model": llm_model,
    }
