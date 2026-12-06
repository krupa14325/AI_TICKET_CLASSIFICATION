from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.mttr import compute_mttr, compute_summary

router = APIRouter(prefix="/api/metrics", tags=["metrics"])


@router.get("/mttr")
def mttr(db: Session = Depends(get_db)) -> dict:
    return compute_mttr(db)


@router.get("/summary")
def summary(db: Session = Depends(get_db)) -> dict:
    return compute_summary(db)
