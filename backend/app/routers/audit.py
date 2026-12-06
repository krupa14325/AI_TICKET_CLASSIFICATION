from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import models
from app.database import get_db

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("/{ticket_id}")
def audit_for_ticket(
    ticket_id: str,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[dict]:
    logs = (
        db.query(models.AuditLog)
        .filter(models.AuditLog.ticket_id == ticket_id)
        .order_by(models.AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "ticket_id": log.ticket_id,
            "analysis_id": log.analysis_id,
            "event_type": log.event_type,
            "actor": log.actor,
            "payload": log.payload,
            "created_at": log.created_at,
        }
        for log in logs
    ]


@router.get("")
def recent_audit(
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[dict]:
    logs = (
        db.query(models.AuditLog)
        .order_by(models.AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "ticket_id": log.ticket_id,
            "analysis_id": log.analysis_id,
            "event_type": log.event_type,
            "actor": log.actor,
            "payload": log.payload,
            "created_at": log.created_at,
        }
        for log in logs
    ]
