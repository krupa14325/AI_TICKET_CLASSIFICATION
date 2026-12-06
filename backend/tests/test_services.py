from app.database import SessionLocal
from app.services import runtime
from app.services.classifier import get_classifier
from app.services.mttr import compute_mttr, compute_summary


def test_retrieval_ranks_vpn_tickets(client):
    with SessionLocal() as db:
        retriever = runtime.get_retriever(db)

    results = retriever.search("VPN connection error from home", top_k=3)

    assert results
    external_ids = {item["external_id"] for item in results}
    assert external_ids & {"T007", "T010"}
    scores = [item["similarity"] for item in results]
    assert scores == sorted(scores, reverse=True)
    assert results[0]["matched_fields"]


def test_classifier_returns_structured_prediction(client):
    with SessionLocal() as db:
        classifier = get_classifier(db)
        result = classifier.classify(
            "Outlook will not log in and password is rejected"
        )

    for field in ("category", "subcategory", "priority", "intent"):
        assert result[field]
    assert 0 <= result["confidence"] <= 100


def test_mttr_metrics(client):
    with SessionLocal() as db:
        metrics = compute_mttr(db)

    assert metrics["resolved_tickets"] >= 9
    assert metrics["avg_mttr_minutes"] is not None
    assert metrics["avg_baseline_minutes"] is not None
    assert metrics["by_category"]


def test_summary_metrics(client):
    with SessionLocal() as db:
        summary = compute_summary(db)

    assert summary["total_tickets"] >= 10
    assert summary["status_counts"]
