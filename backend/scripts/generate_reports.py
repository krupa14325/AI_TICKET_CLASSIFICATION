"""Generate docs/EVALUATION.md and docs/EXAMPLES.md from a throw-away database."""

import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
TMP = Path(tempfile.mkdtemp(prefix="assistant_reports_"))
os.environ["DATABASE_URL"] = f"sqlite:///{(TMP / 'report.db').as_posix()}"
os.environ["FAISS_INDEX_PATH"] = str(TMP / "faiss.index")
os.environ["FAISS_IDS_PATH"] = str(TMP / "faiss_ids.json")

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(ROOT / "backend"))

from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import accuracy_score  # noqa: E402
from sklearn.model_selection import LeaveOneOut, cross_val_predict  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402

from app import models  # noqa: E402
from app.database import SessionLocal, init_db  # noqa: E402
from app.seed import TICKETS, seed_database  # noqa: E402
from app.services import runtime  # noqa: E402
from app.services.analysis import run_analysis  # noqa: E402
from app.services.mttr import compute_mttr, compute_summary  # noqa: E402
from app.services.retrieval import TicketRetriever, to_doc  # noqa: E402

CLASSIFICATION_FIELDS = ["category", "subcategory", "priority", "intent"]

EXAMPLES = [
    {
        "label": "VPN failure from home",
        "title": "VPN not working from home",
        "description": "Cannot connect to the company VPN after logging in today.",
        "symptoms": "VPN authentication error, tunnel does not come up",
        "application": "VPN",
        "affected_service": "VPN Gateway",
        "environment": "Remote",
    },
    {
        "label": "Outlook login failure",
        "title": "Outlook login failure",
        "description": "Outlook keeps rejecting the password for my account.",
        "symptoms": "Repeated credential prompts, mobile mail still syncing",
        "application": "Outlook",
        "affected_service": "Email Service",
        "environment": "Office",
    },
    {
        "label": "Printer not responding",
        "title": "Printer not responding",
        "description": "The office floor printer is not printing queued documents.",
        "symptoms": "Jobs stuck in the queue, printer shows offline",
        "application": "Print Service",
        "affected_service": "Print Service",
        "environment": "Office",
    },
    {
        "label": "Ambiguous low-evidence request",
        "title": "My screen flickers sometimes",
        "description": "The laptop screen flickers occasionally, not sure why.",
        "symptoms": "Intermittent flicker, no error message",
        "application": "",
        "affected_service": "",
        "environment": "Office",
    },
]


def evaluate_classification() -> dict:
    texts = [
        f"{ticket['title']} {ticket['description']}" for ticket in TICKETS
    ]
    results = {}
    for field in CLASSIFICATION_FIELDS:
        labels = [ticket[field] for ticket in TICKETS]
        pipeline = Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(stop_words="english", ngram_range=(1, 2)),
                ),
                ("clf", LogisticRegression(max_iter=1000)),
            ]
        )
        predictions = cross_val_predict(
            pipeline, texts, labels, cv=LeaveOneOut()
        )
        results[field] = round(accuracy_score(labels, predictions) * 100, 2)
    return results


def evaluate_retrieval() -> dict:
    docs = [
        SimpleNamespace(
            id=ticket["external_id"],
            external_id=ticket["external_id"],
            title=ticket["title"],
            description=ticket["description"],
            symptoms=ticket["symptoms"],
            resolution=ticket["resolution"],
            category=ticket["category"],
            subcategory=ticket["subcategory"],
            priority=ticket["priority"],
            affected_service=ticket["affected_service"],
            environment=ticket["environment"],
            status=ticket["status"],
        )
        for ticket in TICKETS
    ]
    retriever = TicketRetriever([to_doc(doc) for doc in docs])

    def related(a: dict, b: dict) -> bool:
        return (
            a["subcategory"] == b["subcategory"]
            or a["affected_service"] == b["affected_service"]
        )

    hits = 0
    evaluated = 0
    rows = []
    for ticket in TICKETS:
        query = (
            f"{ticket['title']} {ticket['description']} {ticket['symptoms']}"
        )
        results = retriever.search(
            query, top_k=3, exclude_id=ticket["external_id"]
        )
        retrieved = [item["external_id"] for item in results]
        expected = [
            other["external_id"]
            for other in TICKETS
            if other["external_id"] != ticket["external_id"]
            and related(ticket, other)
        ]
        if not expected:
            continue
        evaluated += 1
        hit = any(item in retrieved for item in expected)
        hits += 1 if hit else 0
        rows.append(
            {
                "query": ticket["external_id"],
                "expected": expected,
                "retrieved": retrieved,
                "hit": hit,
            }
        )

    return {
        "hit_rate": round(hits / evaluated * 100, 2) if evaluated else None,
        "evaluated": evaluated,
        "rows": rows,
    }


def build_example_markdown(db, retriever) -> str:
    lines = [
        "# Worked Examples",
        "",
        "Each example shows the input ticket, the assistant classification, the "
        "ranked similar historical tickets with source evidence, and the final "
        "recommended resolution. Data is synthetic.",
        "",
    ]

    for index, example in enumerate(EXAMPLES, start=1):
        ticket = models.Ticket(
            title=example["title"],
            description=example["description"],
            symptoms=example["symptoms"],
            application=example["application"],
            affected_service=example["affected_service"],
            environment=example["environment"],
            reporter="demo.analyst",
            category="Unknown",
            subcategory="Unknown",
            intent="Unknown",
            status="new",
            is_synthetic=False,
        )
        db.add(ticket)
        db.flush()
        analysis = run_analysis(db, ticket, retriever)
        classification = analysis.classification or {}

        lines.append(f"## Example {index}: {example['label']}")
        lines.append("")
        lines.append("**Input**")
        lines.append("")
        lines.append(f"- Title: {ticket.title}")
        lines.append(f"- Description: {ticket.description}")
        lines.append(f"- Symptoms: {ticket.symptoms or '—'}")
        lines.append(
            f"- Application / Service / Environment: "
            f"{ticket.application or '—'} / "
            f"{ticket.affected_service or '—'} / "
            f"{ticket.environment or '—'}"
        )
        lines.append("")
        lines.append("**Classification**")
        lines.append("")
        lines.append(
            f"- Category: {classification.get('category')} "
            f"(subcategory {classification.get('subcategory')})"
        )
        lines.append(
            f"- Priority: {classification.get('priority')} · "
            f"Intent: {classification.get('intent')}"
        )
        lines.append(
            f"- Confidence: {analysis.classification_confidence}%"
        )
        lines.append("")
        lines.append("**Similar historical tickets (evidence)**")
        lines.append("")
        lines.append(
            "| Rank | Ticket | Title | Similarity | Matched fields |"
        )
        lines.append("|---|---|---|---|---|")
        for rank, item in enumerate(analysis.similar_tickets or [], start=1):
            lines.append(
                f"| {rank} | {item.get('external_id')} | "
                f"{item.get('title')} | {item.get('similarity')}% | "
                f"{', '.join(item.get('matched_fields') or []) or '—'} |"
            )
        lines.append("")
        for item in (analysis.similar_tickets or [])[:3]:
            lines.append(
                f"- **{item.get('external_id')} — {item.get('title')}**: "
                f"{item.get('excerpt')}  \n"
                f"  Resolution: {item.get('resolution') or '—'}  \n"
                f"  Why it supports the result: {item.get('reason')}"
            )
        lines.append("")
        lines.append("**Recommended resolution**")
        lines.append("")
        lines.append(f"> {analysis.recommendation}")
        lines.append("")
        lines.append(
            f"- Recommendation confidence: "
            f"{analysis.recommendation_confidence}%"
        )
        lines.append(f"- Answer source: {analysis.answer_source}")
        lines.append(
            f"- Low confidence: {analysis.low_confidence} · "
            f"Needs escalation: {analysis.needs_escalation}"
        )
        evidence_ids = [
            item.get("external_id") or item.get("ticket_id")
            for item in (analysis.similar_tickets or [])[:3]
        ]
        lines.append(
            f"- Evidence ticket ids: {', '.join(evidence_ids) or '—'}"
        )
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def build_evaluation_markdown(
    classification: dict, retrieval: dict, mttr: dict, summary: dict
) -> str:
    lines = [
        "# Evaluation Report",
        "",
        "## Dataset",
        "",
        "- 10 synthetic IT tickets (T001–T010) with title, description, "
        "symptoms, category, subcategory, priority, intent, application, "
        "affected service, environment, assignment group and resolution.",
        "- Includes near-duplicate resumes (T007/T010 VPN, T002/T006 Outlook) "
        "to exercise duplicate detection, and open tickets without a "
        "resolution to exercise fallback.",
        "- All records are synthetic; labels are generated, not real-world.",
        "",
        "## Methods",
        "",
        "- **Classification (FR-01):** TF-IDF (1–2 grams) + logistic "
        "regression per field, evaluated with leave-one-out cross-validation.",
        "- **Retrieval (FR-02):** sentence-transformer embeddings "
        "(`all-MiniLM-L6-v2`) indexed with FAISS inner product (cosine). "
        "A ticket counts as relevant when it shares a subcategory or "
        "affected service. Metric: Hit@3.",
        "- **Recommendation (FR-03/04):** Gemini grounded on retrieved "
        "resolved tickets, with a deterministic nearest-resolution fallback.",
        "- **MTTR (FR-09):** computed from `created_at` → `resolved_at` and "
        "compared against a synthetic manual baseline per ticket.",
        "",
        "## Results",
        "",
        "### Classification accuracy (leave-one-out)",
        "",
        "| Field | Accuracy |",
        "|---|---|",
    ]
    for field, value in classification.items():
        lines.append(f"| {field} | {value}% |")
    lines += [
        "",
        "> Subcategory accuracy is low because the 10-ticket set contains "
        "mostly unique subcategories, so leave-one-out cannot learn them. "
        "This is a data-size limitation, not a ranking failure.",
        "",
        "### Duplicate / similarity retrieval",
        "",
        f"- Hit@3 on tickets with a known related ticket: "
        f"**{retrieval['hit_rate']}%** "
        f"({retrieval['evaluated']} queries evaluated).",
        "",
        "| Query | Expected related | Top-3 retrieved | Hit |",
        "|---|---|---|---|",
    ]
    for row in retrieval["rows"]:
        lines.append(
            f"| {row['query']} | {', '.join(row['expected'])} | "
            f"{', '.join(row['retrieved'])} | {row['hit']} |"
        )
    lines += [
        "",
        "### MTTR (synthetic baseline)",
        "",
        f"- Resolved tickets: {mttr['resolved_tickets']}",
        f"- Average MTTR with assistant: {mttr['avg_mttr_minutes']} min",
        f"- Average manual baseline: {mttr['avg_baseline_minutes']} min",
        f"- Improvement: {mttr['improvement_percent']}%",
        f"- Average time to recommendation: "
        f"{mttr['avg_time_to_recommendation_minutes']} min",
        "",
        "### Assistant usage summary",
        "",
        f"- Analyses: {summary['total_analyses']}",
        f"- Escalation rate: {summary['escalation_rate_percent']}%",
        f"- Low-confidence rate: {summary['low_confidence_rate_percent']}%",
        f"- LLM answer rate: {summary['llm_answer_rate_percent']}%",
        f"- Average classification confidence: "
        f"{summary['avg_classification_confidence']}%",
        f"- Average recommendation confidence: "
        f"{summary['avg_recommendation_confidence']}%",
        "",
        "## Observed errors",
        "",
        "- Ambiguous tickets with no matching service produce low similarity; "
        "the assistant escalates instead of inventing a resolution.",
        "- Logistic-regression classification is weak on subcategory because "
        "of the tiny, sparse label set.",
        "- Gemini wording varies between runs; the structured schema keeps "
        "fields stable but narrative text is non-deterministic.",
        "",
        "## Known limitations",
        "",
        "- Only 10 synthetic tickets; accuracy estimates are indicative only.",
        "- Baseline MTTR values are synthetic, not measured from real analysts.",
        "- Retrieval is rebuilt in-process from SQLite and is not yet a "
        "sharded/ANN index; fine for this scale, needs scaling for production.",
        "- Sensitive-content handling is out of scope for the prototype; "
        "no PII redaction is applied.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    init_db()
    with SessionLocal() as db:
        seed_database(db)
        retriever = runtime.get_retriever(db)

        examples_md = build_example_markdown(db, retriever)
        classification = evaluate_classification()
        retrieval = evaluate_retrieval()
        mttr = compute_mttr(db)
        summary = compute_summary(db)
        evaluation_md = build_evaluation_markdown(
            classification, retrieval, mttr, summary
        )

    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "EXAMPLES.md").write_text(examples_md, encoding="utf-8")
    (docs / "EVALUATION.md").write_text(evaluation_md, encoding="utf-8")
    print("Wrote docs/EXAMPLES.md and docs/EVALUATION.md")


if __name__ == "__main__":
    main()
