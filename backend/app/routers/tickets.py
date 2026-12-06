import math
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.deps import get_current_user
from app.models import utcnow
from app.schemas import (
    AnalysisOut,
    AnalyzeResponse,
    FeedbackOut,
    PageMeta,
    PagedTickets,
    StatusUpdate,
    TicketCreate,
    TicketDetail,
    TicketOut,
)
from app.services.analysis import run_analysis
from app.services.runtime import get_retriever

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


def _get_ticket(db: Session, ticket_id: str) -> models.Ticket:
    ticket = db.get(models.Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found"
        )
    return ticket


def _analyze_response(
    db: Session, ticket: models.Ticket
) -> AnalyzeResponse:
    analysis = run_analysis(db, ticket, get_retriever(db))
    db.refresh(ticket)
    return AnalyzeResponse(
        ticket=TicketOut.model_validate(ticket),
        analysis=AnalysisOut.model_validate(analysis),
    )


@router.post("/analyze", response_model=AnalyzeResponse, status_code=201)
def analyze_new_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> AnalyzeResponse:
    ticket = models.Ticket(
        title=payload.title,
        description=payload.description,
        symptoms=payload.symptoms,
        application=payload.application,
        affected_service=payload.affected_service,
        environment=payload.environment,
        assignment_group=payload.assignment_group,
        priority=payload.priority or "Medium",
        reporter=payload.reporter or user.username,
        category="Unknown",
        subcategory="Unknown",
        intent="Unknown",
        status="new",
        is_synthetic=False,
    )
    db.add(ticket)
    db.flush()
    return _analyze_response(db, ticket)


@router.post("/{ticket_id}/analyze", response_model=AnalyzeResponse)
def analyze_existing_ticket(
    ticket_id: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> AnalyzeResponse:
    ticket = _get_ticket(db, ticket_id)
    return _analyze_response(db, ticket)


@router.get("", response_model=PagedTickets)
def list_tickets(
    q: Optional[str] = Query(None),
    category: Optional[str] = None,
    priority: Optional[str] = None,
    status_filter: Optional[str] = Query(None, alias="status"),
    application: Optional[str] = None,
    affected_service: Optional[str] = None,
    environment: Optional[str] = None,
    assignment_group: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> PagedTickets:
    query = db.query(models.Ticket)

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                models.Ticket.title.ilike(like),
                models.Ticket.description.ilike(like),
                models.Ticket.symptoms.ilike(like),
            )
        )
    if category:
        query = query.filter(models.Ticket.category == category)
    if priority:
        query = query.filter(models.Ticket.priority == priority)
    if status_filter:
        query = query.filter(models.Ticket.status == status_filter)
    if application:
        query = query.filter(models.Ticket.application == application)
    if affected_service:
        query = query.filter(
            models.Ticket.affected_service == affected_service
        )
    if environment:
        query = query.filter(models.Ticket.environment == environment)
    if assignment_group:
        query = query.filter(
            models.Ticket.assignment_group == assignment_group
        )
    if date_from:
        query = query.filter(models.Ticket.created_at >= date_from)
    if date_to:
        query = query.filter(models.Ticket.created_at <= date_to)

    total = query.count()
    items = (
        query.order_by(models.Ticket.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return PagedTickets(
        items=[TicketOut.model_validate(item) for item in items],
        meta=PageMeta(
            total=total,
            page=page,
            page_size=page_size,
            pages=math.ceil(total / page_size) if page_size else 0,
        ),
    )


@router.get("/filters")
def filter_options(db: Session = Depends(get_db)) -> dict:
    def distinct(column):
        return [
            value
            for (value,) in db.query(column).distinct().all()
            if value not in (None, "")
        ]

    return {
        "category": sorted(distinct(models.Ticket.category)),
        "priority": sorted(distinct(models.Ticket.priority)),
        "status": sorted(distinct(models.Ticket.status)),
        "application": sorted(distinct(models.Ticket.application)),
        "affected_service": sorted(distinct(models.Ticket.affected_service)),
        "environment": sorted(distinct(models.Ticket.environment)),
        "assignment_group": sorted(
            distinct(models.Ticket.assignment_group)
        ),
    }


@router.get("/{ticket_id}", response_model=TicketDetail)
def get_ticket(
    ticket_id: str, db: Session = Depends(get_db)
) -> TicketDetail:
    ticket = _get_ticket(db, ticket_id)
    analyses = (
        db.query(models.Analysis)
        .filter(models.Analysis.ticket_id == ticket.id)
        .order_by(models.Analysis.created_at.desc())
        .all()
    )
    feedback = (
        db.query(models.Feedback)
        .filter(
            models.Feedback.analysis_id.in_(
                [analysis.id for analysis in analyses] or [""]
            )
        )
        .order_by(models.Feedback.created_at.desc())
        .all()
    )

    return TicketDetail(
        ticket=TicketOut.model_validate(ticket),
        analyses=[AnalysisOut.model_validate(a) for a in analyses],
        feedback=[FeedbackOut.model_validate(f) for f in feedback],
    )


@router.patch("/{ticket_id}/status", response_model=TicketOut)
def update_status(
    ticket_id: str,
    payload: StatusUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
) -> TicketOut:
    ticket = _get_ticket(db, ticket_id)
    previous = ticket.status
    ticket.status = payload.status

    if payload.status == "resolved":
        if ticket.resolved_at is None:
            ticket.resolved_at = utcnow()
    elif previous == "resolved" and payload.status != "resolved":
        ticket.resolved_at = None

    ticket.updated_at = utcnow()

    db.add(
        models.AuditLog(
            ticket_id=ticket.id,
            event_type="status_changed",
            actor=user.username,
            payload={"from": previous, "to": payload.status},
        )
    )
    db.commit()
    db.refresh(ticket)
    return TicketOut.model_validate(ticket)
