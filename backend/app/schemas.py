from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from ai_engine.models import ClassificationOutput


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = ""
    symptoms: str = ""
    application: str = ""
    affected_service: str = ""
    environment: str = ""
    assignment_group: str = ""
    priority: Optional[str] = None
    reporter: str = "unknown"


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    external_id: Optional[str] = None
    title: str
    description: str
    symptoms: str
    resolution: str
    category: str
    subcategory: str
    priority: str
    intent: str
    application: str
    affected_service: str
    environment: str
    assignment_group: str
    status: str
    reporter: str
    is_synthetic: bool
    created_at: Optional[datetime] = None
    recommendation_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    baseline_minutes: Optional[int] = None


class StatusUpdate(BaseModel):
    status: Literal["new", "in_progress", "resolved", "escalated"]


class EvidenceItem(BaseModel):
    ticket_id: str
    external_id: Optional[str] = None
    title: str = ""
    excerpt: str = ""
    resolution: str = ""
    category: str = ""
    affected_service: str = ""
    similarity: float = 0.0
    matched_fields: list[str] = Field(default_factory=list)
    reason: str = ""


class FeedbackCreate(BaseModel):
    decision: Literal["useful", "incorrect", "unresolved"]
    comment: str = ""
    reviewer: Optional[str] = None


class FeedbackOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    analysis_id: str
    decision: str
    comment: str
    reviewer: str
    created_at: Optional[datetime] = None


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    ticket_id: str
    classification: ClassificationOutput
    similar_tickets: list[EvidenceItem] = Field(default_factory=list)
    recommendation: str
    recommendation_confidence: float
    classification_confidence: float
    needs_escalation: bool
    low_confidence: bool
    answer_source: str
    model_name: str
    latency_ms: float
    reviewer_decision: Optional[str] = None
    created_at: Optional[datetime] = None


class AnalyzeResponse(BaseModel):
    ticket: TicketOut
    analysis: AnalysisOut


class TicketDetail(BaseModel):
    ticket: TicketOut
    analyses: list[AnalysisOut] = Field(default_factory=list)
    feedback: list[FeedbackOut] = Field(default_factory=list)


class PageMeta(BaseModel):
    total: int
    page: int
    page_size: int
    pages: int


class PagedTickets(BaseModel):
    items: list[TicketOut]
    meta: PageMeta


class AuditExport(BaseModel):
    analysis: AnalysisOut
    ticket: TicketOut
    feedback: list[FeedbackOut] = Field(default_factory=list)
