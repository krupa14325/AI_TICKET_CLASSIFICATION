from __future__ import annotations

from typing import Iterable, Mapping, Optional, Union

from ai_engine.client import LLMClient
from ai_engine.models import AnswerOutput, ClassificationOutput, SimilarTicket
from ai_engine.prompts import (
    ANSWER_SYSTEM_PROMPT,
    CLASSIFICATION_SYSTEM_PROMPT,
    build_answer_prompt,
    build_classification_prompt,
    format_context,
    load_taxonomy,
)


def generate_answer(
    query: str,
    context: str,
    client: Optional[LLMClient] = None,
) -> str:
    """Generate a plain-text grounded answer (backwards compatible entry point)."""

    client = client or LLMClient()
    prompt = build_answer_prompt(query, context)
    return client.generate_text(prompt, system_instruction=ANSWER_SYSTEM_PROMPT)


def generate_structured_answer(
    query: str,
    context: str,
    client: Optional[LLMClient] = None,
) -> AnswerOutput:
    """Generate a structured, validated answer grounded in the context."""

    client = client or LLMClient()
    prompt = build_answer_prompt(query, context)
    return client.generate_structured(
        prompt,
        AnswerOutput,
        system_instruction=ANSWER_SYSTEM_PROMPT,
    )


def generate_answer_from_tickets(
    query: str,
    similar_tickets: Iterable[Union[SimilarTicket, Mapping]],
    client: Optional[LLMClient] = None,
) -> AnswerOutput:
    """Generate a structured answer directly from retrieved tickets."""

    context = format_context(similar_tickets)
    return generate_structured_answer(query, context, client=client)


def classify_ticket(
    ticket_text: str,
    client: Optional[LLMClient] = None,
    taxonomy: Optional[Mapping] = None,
) -> ClassificationOutput:
    """Classify a ticket with the LLM using a constrained, structured output."""

    client = client or LLMClient()
    taxonomy = taxonomy or load_taxonomy()
    prompt = build_classification_prompt(ticket_text, taxonomy)
    return client.generate_structured(
        prompt,
        ClassificationOutput,
        system_instruction=CLASSIFICATION_SYSTEM_PROMPT,
    )
