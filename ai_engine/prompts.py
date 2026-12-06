from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Union

from ai_engine.config import DEFAULT_DATA_PATH
from ai_engine.models import SimilarTicket

TAXONOMY_COLUMNS = ("category", "subcategory", "priority", "intent")

CLASSIFICATION_SYSTEM_PROMPT = (
    "You are an enterprise IT service desk classifier. "
    "Assign the most appropriate category, subcategory, priority and intent "
    "to the incoming ticket using ONLY the provided taxonomy values. "
    "Return a calibrated confidence score between 0 and 100 and a short rationale."
)

ANSWER_SYSTEM_PROMPT = (
    "You are an enterprise IT support assistant. "
    "Answer the employee's question using ONLY the historical ticket context provided. "
    "If the context does not contain enough information, say so explicitly, set "
    "needs_escalation to true, and do not invent troubleshooting steps. "
    "Reference the historical ticket ids you relied on."
)


def load_taxonomy(
    dataset_path: Union[str, Path, None] = None,
) -> Dict[str, List[str]]:
    """Read the allowed values for each taxonomy column from the dataset."""

    path = Path(dataset_path) if dataset_path else DEFAULT_DATA_PATH
    taxonomy: Dict[str, List[str]] = {column: [] for column in TAXONOMY_COLUMNS}

    if not path.exists():
        return taxonomy

    with path.open(newline="", encoding="utf-8") as handle:
        rows = [
            row
            for row in csv.reader(handle)
            if any(cell.strip() for cell in row)
        ]

    if not rows:
        return taxonomy

    header = [cell.strip() for cell in rows[0]]
    indices = {
        column: header.index(column)
        for column in TAXONOMY_COLUMNS
        if column in header
    }

    for row in rows[1:]:
        for column, index in indices.items():
            value = row[index].strip() if index < len(row) else ""
            if value and value not in taxonomy[column]:
                taxonomy[column].append(value)

    return taxonomy


def format_taxonomy(taxonomy: Mapping[str, Iterable[str]]) -> str:
    lines = []
    for column, values in taxonomy.items():
        joined = ", ".join(values) if values else "(none)"
        lines.append(f"- {column}: {joined}")
    return "\n".join(lines)


def format_context(
    similar_tickets: Iterable[Union[SimilarTicket, Mapping]],
) -> str:
    """Render retrieved tickets into a compact context block for the prompt."""

    blocks: List[str] = []
    for item in similar_tickets:
        if isinstance(item, Mapping):
            ticket_id = item.get("ticket_id", "unknown")
            title = item.get("title", "")
            description = item.get("description", "")
            resolution = item.get("resolution", "")
            similarity = item.get("similarity", 0)
        else:
            ticket_id = item.ticket_id
            title = item.title
            description = getattr(item, "description", "")
            resolution = getattr(item, "resolution", "")
            similarity = item.similarity

        blocks.append(
            f"Ticket ID: {ticket_id}\n"
            f"Title: {title}\n"
            f"Symptoms/Description: {description}\n"
            f"Resolution: {resolution}\n"
            f"Similarity: {similarity}"
        )

    return "\n\n".join(blocks) if blocks else "(no similar tickets found)"


def build_classification_prompt(
    ticket_text: str,
    taxonomy: Mapping[str, Iterable[str]],
) -> str:
    return (
        "Classify the following IT ticket.\n\n"
        f"TICKET:\n{ticket_text}\n\n"
        "ALLOWED TAXONOMY VALUES:\n"
        f"{format_taxonomy(taxonomy)}\n\n"
        "Use only values from the taxonomy above."
    )


def build_answer_prompt(query: str, context: str) -> str:
    return (
        "EMPLOYEE QUESTION:\n"
        f"{query}\n\n"
        "HISTORICAL TICKET CONTEXT:\n"
        f"{context}\n\n"
        "Provide a clear, grounded answer for the employee."
    )
