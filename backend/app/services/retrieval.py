import json
import re
import threading
from dataclasses import asdict, dataclass
from typing import Iterable

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings

_lock = threading.Lock()
_embedder: SentenceTransformer | None = None

STOPWORDS = {
    "the", "a", "an", "to", "of", "and", "or", "is", "are", "am", "be", "in",
    "on", "for", "from", "with", "my", "i", "it", "this", "that", "not",
    "cannot", "can", "unable", "working", "work", "issue", "error", "when",
    "at", "as", "we", "you", "your", "our",
}


def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        with _lock:
            if _embedder is None:
                _embedder = SentenceTransformer(settings.embedding_model_name)
    return _embedder


@dataclass
class TicketDoc:
    id: str
    external_id: str | None
    title: str
    description: str
    symptoms: str
    resolution: str
    category: str
    subcategory: str
    priority: str
    affected_service: str
    environment: str
    status: str


def to_doc(ticket) -> TicketDoc:
    return TicketDoc(
        id=ticket.id,
        external_id=ticket.external_id,
        title=ticket.title,
        description=ticket.description,
        symptoms=ticket.symptoms,
        resolution=ticket.resolution,
        category=ticket.category,
        subcategory=ticket.subcategory,
        priority=ticket.priority,
        affected_service=ticket.affected_service,
        environment=ticket.environment,
        status=ticket.status,
    )


def doc_text(doc: TicketDoc) -> str:
    return (
        f"{doc.title}. {doc.description}. "
        f"Symptoms: {doc.symptoms}. "
        f"Service: {doc.affected_service}. "
        f"Category: {doc.category}. Environment: {doc.environment}."
    )


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    return {word for word in words if len(word) > 2 and word not in STOPWORDS}


def _matched_fields(query: str, doc: TicketDoc) -> list[str]:
    query_tokens = _tokens(query)
    fields = {
        "title": doc.title,
        "description": doc.description,
        "symptoms": doc.symptoms,
        "affected_service": doc.affected_service,
        "category": doc.category,
    }
    return [
        name
        for name, value in fields.items()
        if query_tokens & _tokens(value)
    ]


def build_evidence(query: str, doc: TicketDoc, similarity: float) -> dict:
    matched = _matched_fields(query, doc)
    excerpt_source = doc.description or doc.symptoms or doc.title
    excerpt = excerpt_source[:280]
    if matched:
        reason = (
            "Matches on " + ", ".join(matched) + " with similar symptoms/service."
        )
    else:
        reason = "Semantically similar ticket based on embedding similarity."

    return {
        "ticket_id": doc.id,
        "external_id": doc.external_id,
        "title": doc.title,
        "excerpt": excerpt,
        "description": doc.description,
        "symptoms": doc.symptoms,
        "resolution": doc.resolution,
        "category": doc.category,
        "affected_service": doc.affected_service,
        "similarity": round(float(similarity), 2),
        "matched_fields": matched,
        "reason": reason,
    }


class TicketRetriever:
    def __init__(self, docs: Iterable[TicketDoc]):
        self.docs = list(docs)
        self.embedder = get_embedder()
        self.index: faiss.Index | None = None
        self.dimension = 0

        if self.docs:
            embeddings = self.embedder.encode(
                [doc_text(doc) for doc in self.docs],
                normalize_embeddings=True,
                convert_to_numpy=True,
            ).astype("float32")
            faiss.normalize_L2(embeddings)
            self.dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(self.dimension)
            self.index.add(embeddings)

    def search(
        self,
        query: str,
        top_k: int = 3,
        exclude_id: str | None = None,
    ) -> list[dict]:
        if self.index is None or self.index.ntotal == 0:
            return []

        vector = self.embedder.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
        ).astype("float32")
        faiss.normalize_L2(vector)

        over_fetch = min(self.index.ntotal, max(top_k * 4, top_k))
        scores, indices = self.index.search(vector, over_fetch)

        results: list[dict] = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            doc = self.docs[int(index)]
            if exclude_id and doc.id == exclude_id:
                continue
            results.append(build_evidence(query, doc, float(score) * 100))
            if len(results) >= top_k:
                break
        return results

    def save(self) -> None:
        if self.index is not None:
            faiss.write_index(self.index, str(settings.faiss_index_path))
        settings.faiss_ids_path.write_text(
            json.dumps(
                {
                    "dimension": self.dimension,
                    "ids": [doc.id for doc in self.docs],
                },
                indent=2,
            ),
            encoding="utf-8",
        )


def build_retriever(tickets: Iterable) -> TicketRetriever:
    retriever = TicketRetriever(to_doc(ticket) for ticket in tickets)
    retriever.save()
    return retriever
