import time

from ai_engine.client import LLMClient
from ai_engine.generator import generate_answer_from_tickets
from ai_engine.models import AnswerOutput

from app.config import settings

_llm: LLMClient | None = None


def get_llm() -> LLMClient:
    global _llm
    if _llm is None:
        _llm = LLMClient()
    return _llm


def _fallback(context_items: list[dict]) -> AnswerOutput:
    if not context_items:
        return AnswerOutput(
            answer=(
                "No sufficiently similar resolved tickets were found, so there "
                "is not enough evidence to recommend a resolution. Escalate for "
                "human review."
            ),
            referenced_ticket_ids=[],
            confidence=0.0,
            needs_escalation=True,
        )

    top = context_items[0]
    reference = top.get("external_id") or top.get("ticket_id")
    title = top.get("title", "")
    resolution = top.get("resolution", "")

    return AnswerOutput(
        answer=(
            f"Based on similar ticket {reference} ('{title}'), the recommended "
            f"resolution is: {resolution}"
        ),
        referenced_ticket_ids=[reference] if reference else [],
        confidence=float(top.get("similarity", 0.0)),
        needs_escalation=not bool(resolution),
    )


def recommend(query: str, evidence: list[dict]) -> dict:
    started = time.perf_counter()

    context_items = [
        {
            **item,
            "ticket_id": item.get("external_id") or item.get("ticket_id"),
        }
        for item in evidence
        if item.get("resolution")
    ]
    top_similarity = float(evidence[0]["similarity"]) if evidence else 0.0

    llm = get_llm()
    source = "fallback"
    answer = _fallback(context_items)

    if context_items and llm.available:
        try:
            answer = generate_answer_from_tickets(
                query, context_items, client=llm
            )
            source = "llm"
        except Exception:
            answer = _fallback(context_items)
            source = "fallback"

    latency_ms = round((time.perf_counter() - started) * 1000, 2)

    low_similarity = top_similarity < settings.low_similarity_threshold
    low_answer = float(answer.confidence) < settings.low_answer_confidence
    needs_escalation = (
        bool(answer.needs_escalation) or low_similarity or not context_items
    )

    return {
        "recommendation": answer.answer,
        "recommendation_confidence": round(float(answer.confidence), 2),
        "needs_escalation": needs_escalation,
        "low_similarity": low_similarity,
        "low_answer": low_answer,
        "answer_source": source,
        "model_name": llm.model if source == "llm" else "",
        "latency_ms": latency_ms,
        "referenced_ticket_ids": answer.referenced_ticket_ids,
        "top_similarity": top_similarity,
    }
