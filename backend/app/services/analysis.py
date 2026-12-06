from sqlalchemy.orm import Session

from ai_engine.models import ClassificationOutput

from app import models
from app.config import settings
from app.models import utcnow
from app.services.classifier import get_classifier
from app.services.recommendation import recommend
from app.services.retrieval import TicketRetriever


def ticket_query_text(ticket: models.Ticket) -> str:
    parts = [ticket.title, ticket.description]
    if ticket.symptoms:
        parts.append(f"Symptoms: {ticket.symptoms}")
    if ticket.affected_service:
        parts.append(f"Service: {ticket.affected_service}")
    if ticket.category and ticket.category != "Unknown":
        parts.append(f"Category: {ticket.category}")
    return ". ".join(part for part in parts if part)


def _to_classification(raw: dict) -> ClassificationOutput:
    return ClassificationOutput(
        category=str(raw.get("category", "Unknown")),
        subcategory=str(raw.get("subcategory", "Unknown")),
        priority=str(raw.get("priority", "Medium")),
        intent=str(raw.get("intent", "Unknown")),
        confidence=float(raw.get("confidence", 0.0)),
        rationale=str(
            raw.get("rationale", "TF-IDF + LogisticRegression classifier")
        ),
    )


def run_analysis(
    db: Session,
    ticket: models.Ticket,
    retriever: TicketRetriever,
) -> models.Analysis:
    text = ticket_query_text(ticket)

    classifier = get_classifier(db)
    classification = _to_classification(classifier.classify(text))

    if ticket.category in ("", "Unknown"):
        ticket.category = classification.category
        ticket.subcategory = classification.subcategory
        ticket.priority = classification.priority
        ticket.intent = classification.intent

    evidence = retriever.search(
        text,
        top_k=settings.top_k_similar,
        exclude_id=ticket.id,
    )
    recommendation = recommend(text, evidence)

    low_confidence = (
        recommendation["low_answer"]
        or recommendation["low_similarity"]
        or classification.confidence < settings.low_classification_confidence
    )

    analysis = models.Analysis(
        ticket_id=ticket.id,
        classification=classification.model_dump(),
        similar_tickets=evidence,
        recommendation=recommendation["recommendation"],
        recommendation_confidence=recommendation["recommendation_confidence"],
        classification_confidence=classification.confidence,
        needs_escalation=recommendation["needs_escalation"],
        low_confidence=low_confidence,
        answer_source=recommendation["answer_source"],
        model_name=recommendation["model_name"],
        latency_ms=recommendation["latency_ms"],
    )

    if ticket.recommendation_at is None:
        ticket.recommendation_at = utcnow()
    ticket.updated_at = utcnow()

    db.add(analysis)
    db.flush()

    db.add(
        models.AuditLog(
            ticket_id=ticket.id,
            analysis_id=analysis.id,
            event_type="analysis_created",
            actor="assistant",
            payload={
                "input": {
                    "title": ticket.title,
                    "description": ticket.description,
                    "symptoms": ticket.symptoms,
                    "affected_service": ticket.affected_service,
                    "application": ticket.application,
                    "environment": ticket.environment,
                },
                "classification": analysis.classification,
                "evidence": evidence,
                "recommendation": {
                    "text": analysis.recommendation,
                    "confidence": analysis.recommendation_confidence,
                    "needs_escalation": analysis.needs_escalation,
                    "low_confidence": low_confidence,
                    "answer_source": analysis.answer_source,
                },
                "reviewer_decision": None,
            },
        )
    )

    db.commit()
    db.refresh(analysis)
    return analysis
