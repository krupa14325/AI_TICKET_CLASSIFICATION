from collections import defaultdict

from sqlalchemy.orm import Session

from app import models


def _minutes(start, end) -> float | None:
    if start is None or end is None:
        return None
    return round((end - start).total_seconds() / 60.0, 2)


def _average(values: list[float]) -> float | None:
    if not values:
        return None
    return round(sum(values) / len(values), 2)


def compute_mttr(db: Session) -> dict:
    tickets = (
        db.query(models.Ticket)
        .filter(models.Ticket.resolved_at.isnot(None))
        .all()
    )

    overall_mttr: list[float] = []
    baseline_values: list[float] = []
    time_to_recommendation: list[float] = []
    by_category: dict[str, dict] = defaultdict(
        lambda: {"mttr": [], "baseline": [], "count": 0}
    )

    for ticket in tickets:
        mttr = _minutes(ticket.created_at, ticket.resolved_at)
        if mttr is None:
            continue
        overall_mttr.append(mttr)

        bucket = by_category[ticket.category]
        bucket["mttr"].append(mttr)
        bucket["count"] += 1

        if ticket.baseline_minutes is not None:
            baseline_values.append(float(ticket.baseline_minutes))
            bucket["baseline"].append(float(ticket.baseline_minutes))

        if ticket.recommendation_at is not None:
            time_to_recommendation.append(
                _minutes(ticket.created_at, ticket.recommendation_at)
            )

    avg_mttr = _average(overall_mttr)
    avg_baseline = _average(baseline_values)
    improvement = None
    if avg_mttr is not None and avg_baseline:
        improvement = round((avg_baseline - avg_mttr) / avg_baseline * 100, 2)

    categories = []
    for category, data in sorted(by_category.items()):
        avg_cat_mttr = _average(data["mttr"])
        avg_cat_baseline = _average(data["baseline"])
        cat_improvement = None
        if avg_cat_mttr is not None and avg_cat_baseline:
            cat_improvement = round(
                (avg_cat_baseline - avg_cat_mttr) / avg_cat_baseline * 100, 2
            )
        categories.append(
            {
                "category": category,
                "ticket_count": data["count"],
                "avg_mttr_minutes": avg_cat_mttr,
                "avg_baseline_minutes": avg_cat_baseline,
                "improvement_percent": cat_improvement,
            }
        )

    return {
        "resolved_tickets": len(overall_mttr),
        "avg_mttr_minutes": avg_mttr,
        "avg_baseline_minutes": avg_baseline,
        "improvement_percent": improvement,
        "avg_time_to_recommendation_minutes": _average(time_to_recommendation),
        "by_category": categories,
    }


def compute_summary(db: Session) -> dict:
    tickets = db.query(models.Ticket).all()
    analyses = db.query(models.Analysis).all()
    feedback = db.query(models.Feedback).all()

    status_counts: dict[str, int] = defaultdict(int)
    category_counts: dict[str, int] = defaultdict(int)
    for ticket in tickets:
        status_counts[ticket.status] += 1
        category_counts[ticket.category] += 1

    feedback_counts: dict[str, int] = defaultdict(int)
    for item in feedback:
        feedback_counts[item.decision] += 1

    escalations = sum(1 for a in analyses if a.needs_escalation)
    low_conf = sum(1 for a in analyses if a.low_confidence)
    llm_answers = sum(1 for a in analyses if a.answer_source == "llm")

    avg_class_conf = _average([a.classification_confidence for a in analyses])
    avg_rec_conf = _average([a.recommendation_confidence for a in analyses])
    avg_latency = _average([a.latency_ms for a in analyses])

    def _rate(count: int) -> float | None:
        if not analyses:
            return None
        return round(count / len(analyses) * 100, 2)

    return {
        "total_tickets": len(tickets),
        "total_analyses": len(analyses),
        "status_counts": dict(status_counts),
        "category_counts": dict(category_counts),
        "escalation_rate_percent": _rate(escalations),
        "low_confidence_rate_percent": _rate(low_conf),
        "llm_answer_rate_percent": _rate(llm_answers),
        "avg_classification_confidence": avg_class_conf,
        "avg_recommendation_confidence": avg_rec_conf,
        "avg_latency_ms": avg_latency,
        "feedback_counts": dict(feedback_counts),
    }
