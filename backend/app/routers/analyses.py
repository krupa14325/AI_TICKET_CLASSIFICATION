import csv
import io
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.deps import get_current_user
from app.schemas import (
    AnalysisOut,
    AuditExport,
    FeedbackCreate,
    FeedbackOut,
    TicketOut,
)

router = APIRouter(prefix="/api/analyses", tags=["analyses"])


def _get_analysis(db: Session, analysis_id: str) -> models.Analysis:
    analysis = db.get(models.Analysis, analysis_id)
    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found",
        )
    return analysis


@router.get("/{analysis_id}", response_model=AnalysisOut)
def get_analysis(
    analysis_id: str, db: Session = Depends(get_db)
) -> AnalysisOut:
    return AnalysisOut.model_validate(_get_analysis(db, analysis_id))


@router.post(
    "/{analysis_id}/feedback",
    response_model=FeedbackOut,
    status_code=201,
)
def submit_feedback(
    analysis_id: str,
    payload: FeedbackCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> FeedbackOut:
    analysis = _get_analysis(db, analysis_id)

    feedback = models.Feedback(
        analysis_id=analysis.id,
        decision=payload.decision,
        comment=payload.comment,
        reviewer=payload.reviewer or user.username,
    )
    analysis.reviewer_decision = payload.decision

    db.add(feedback)
    db.add(
        models.AuditLog(
            ticket_id=analysis.ticket_id,
            analysis_id=analysis.id,
            event_type="feedback_submitted",
            actor=user.username,
            payload={
                "decision": payload.decision,
                "comment": payload.comment,
            },
        )
    )
    db.commit()
    db.refresh(feedback)
    return FeedbackOut.model_validate(feedback)


@router.get("/{analysis_id}/export")
def export_analysis(
    analysis_id: str,
    export_format: Literal["json", "csv"] = Query("json", alias="format"),
    db: Session = Depends(get_db),
):
    analysis = _get_analysis(db, analysis_id)
    ticket = db.get(models.Ticket, analysis.ticket_id)
    feedback = (
        db.query(models.Feedback)
        .filter(models.Feedback.analysis_id == analysis.id)
        .all()
    )

    if export_format == "csv":
        classification = analysis.classification or {}
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(
            [
                "analysis_id",
                "ticket_external_id",
                "ticket_title",
                "category",
                "subcategory",
                "priority",
                "intent",
                "classification_confidence",
                "recommendation",
                "recommendation_confidence",
                "needs_escalation",
                "low_confidence",
                "answer_source",
                "evidence",
                "reviewer_decision",
            ]
        )
        writer.writerow(
            [
                analysis.id,
                ticket.external_id if ticket else "",
                ticket.title if ticket else "",
                classification.get("category", ""),
                classification.get("subcategory", ""),
                classification.get("priority", ""),
                classification.get("intent", ""),
                analysis.classification_confidence,
                analysis.recommendation,
                analysis.recommendation_confidence,
                analysis.needs_escalation,
                analysis.low_confidence,
                analysis.answer_source,
                " | ".join(
                    item.get("external_id") or item.get("ticket_id", "")
                    for item in (analysis.similar_tickets or [])
                ),
                analysis.reviewer_decision or "",
            ]
        )
        return StreamingResponse(
            iter([buffer.getvalue()]),
            media_type="text/csv",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="analysis_{analysis.id}.csv"'
                )
            },
        )

    return AuditExport(
        analysis=AnalysisOut.model_validate(analysis),
        ticket=TicketOut.model_validate(ticket),
        feedback=[FeedbackOut.model_validate(item) for item in feedback],
    )
