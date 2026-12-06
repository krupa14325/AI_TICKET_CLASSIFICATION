from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.deps import get_current_user
from app.services import runtime

router = APIRouter(prefix="/api/index", tags=["index"])


@router.post("/rebuild")
def rebuild_index(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> dict:
    retriever = runtime.rebuild(db)
    return {
        "rebuilt": True,
        "vectors": retriever.index.ntotal if retriever.index is not None else 0,
        "tickets": len(retriever.docs),
        "actor": user.username,
    }


@router.get("/status")
def index_status(db: Session = Depends(get_db)) -> dict:
    retriever = runtime.get_retriever(db)
    return {
        "ready": runtime.is_ready(),
        "vectors": retriever.index.ntotal if retriever.index is not None else 0,
        "documents": len(retriever.docs),
    }
