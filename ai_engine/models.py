from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class ClassificationOutput(BaseModel):
    """Structured classification produced by the LLM or the ML model."""

    category: str = Field(..., description="Top level ticket category.")
    subcategory: str = Field(..., description="Subcategory within the category.")
    priority: str = Field(..., description="Ticket priority, e.g. Low, Medium, High.")
    intent: str = Field(..., description="Short label describing the user's intent.")
    confidence: float = Field(
        ...,
        ge=0,
        le=100,
        description="Confidence score for the classification in the range 0-100.",
    )
    rationale: str = Field(
        default="",
        description="Brief justification for the chosen classification.",
    )


class SimilarTicket(BaseModel):
    """A historical ticket retrieved as similar to the incoming ticket."""

    ticket_id: str = Field(..., description="Identifier of the historical ticket.")
    title: str = Field(default="", description="Title of the historical ticket.")
    similarity: float = Field(
        default=0.0,
        ge=0,
        le=100,
        description="Similarity score against the incoming ticket (0-100).",
    )
    resolution: str = Field(
        default="", description="Known resolution for the historical ticket."
    )


class AnswerOutput(BaseModel):
    """Structured answer generated from retrieved historical tickets."""

    answer: str = Field(..., description="Grounded answer for the employee.")
    referenced_ticket_ids: List[str] = Field(
        default_factory=list,
        description="Historical ticket ids used to build the answer.",
    )
    confidence: float = Field(
        default=0.0,
        ge=0,
        le=100,
        description="Confidence that the answer is grounded in the context (0-100).",
    )
    needs_escalation: bool = Field(
        default=False,
        description="True when the context is insufficient and a human should step in.",
    )


class TicketAnalysis(BaseModel):
    """Full result returned by the end-to-end pipeline."""

    ticket_text: str
    classification: ClassificationOutput
    similar_tickets: List[SimilarTicket] = Field(default_factory=list)
    answer: AnswerOutput
    answer_source: str = Field(
        default="llm",
        description="Where the answer came from: 'llm' or 'fallback'.",
    )
