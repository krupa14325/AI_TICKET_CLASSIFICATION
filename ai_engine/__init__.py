"""LLM-powered assistant for IT ticket classification and resolution answers."""

from ai_engine.client import (
    LLMClient,
    LLMEmptyResponseError,
    LLMUnavailableError,
)
from ai_engine.generator import (
    classify_ticket,
    generate_answer,
    generate_answer_from_tickets,
    generate_structured_answer,
)
from ai_engine.models import (
    AnswerOutput,
    ClassificationOutput,
    SimilarTicket,
    TicketAnalysis,
)
from ai_engine.pipeline import TicketAssistant

__all__ = [
    "LLMClient",
    "LLMEmptyResponseError",
    "LLMUnavailableError",
    "TicketAssistant",
    "TicketAnalysis",
    "ClassificationOutput",
    "SimilarTicket",
    "AnswerOutput",
    "generate_answer",
    "generate_structured_answer",
    "generate_answer_from_tickets",
    "classify_ticket",
]
