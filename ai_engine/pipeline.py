from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional

from ai_engine.client import LLMClient
from ai_engine.config import DEFAULT_DATA_PATH, TOP_K_SIMILAR
from ai_engine.generator import generate_answer_from_tickets
from ai_engine.models import (
    AnswerOutput,
    ClassificationOutput,
    SimilarTicket,
    TicketAnalysis,
)


class TicketAssistant:
    """End-to-end assistant: classify + retrieve similar tickets + generate answer.

    Components can be injected so the pipeline is testable without loading the
    machine-learning models or touching the network.
    """

    def __init__(
        self,
        classifier: Any = None,
        similarity: Any = None,
        llm: Optional[LLMClient] = None,
        data_path: Optional[str] = None,
        top_k: int = TOP_K_SIMILAR,
    ) -> None:
        self._classifier = classifier
        self._similarity = similarity
        self._llm = llm
        self.data_path = data_path or str(DEFAULT_DATA_PATH)
        self.top_k = top_k

    @property
    def llm(self) -> LLMClient:
        if self._llm is None:
            self._llm = LLMClient()
        return self._llm

    def _get_classifier(self) -> Any:
        if self._classifier is None:
            from member1.analyzer import TicketClassifier

            self._classifier = TicketClassifier(self.data_path)
        return self._classifier

    def _get_similarity(self) -> Any:
        if self._similarity is None:
            from member1.similarity import TicketSimilarity

            self._similarity = TicketSimilarity(self.data_path)
        return self._similarity

    @staticmethod
    def _to_classification(raw: Any) -> ClassificationOutput:
        if isinstance(raw, ClassificationOutput):
            return raw

        if not isinstance(raw, Mapping):
            raise TypeError(
                "Classifier must return a ClassificationOutput or a mapping."
            )

        return ClassificationOutput(
            category=str(raw.get("category", "Unknown")),
            subcategory=str(raw.get("subcategory", "Unknown")),
            priority=str(raw.get("priority", "Unknown")),
            intent=str(raw.get("intent", "Unknown")),
            confidence=float(raw.get("confidence", 0.0)),
            rationale=str(
                raw.get(
                    "rationale",
                    "TF-IDF + LogisticRegression classifier",
                )
            ),
        )

    def classify(self, ticket_text: str) -> ClassificationOutput:
        return self._to_classification(
            self._get_classifier().classify(ticket_text)
        )

    def find_similar(
        self, ticket_text: str, top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        return self._get_similarity().find_similar(
            ticket_text, top_k=top_k or self.top_k
        )

    def _fallback_answer(
        self, similar_tickets: List[Mapping[str, Any]]
    ) -> AnswerOutput:
        if not similar_tickets:
            return AnswerOutput(
                answer=(
                    "No similar historical tickets were found, so there is "
                    "insufficient information to recommend a resolution."
                ),
                referenced_ticket_ids=[],
                confidence=0.0,
                needs_escalation=True,
            )

        top = similar_tickets[0]
        ticket_id = top.get("ticket_id", "unknown")
        title = top.get("title", "")
        resolution = top.get("resolution", "")

        return AnswerOutput(
            answer=(
                f"Based on similar ticket {ticket_id} ('{title}'), the "
                f"recommended resolution is: {resolution}"
            ),
            referenced_ticket_ids=[ticket_id],
            confidence=float(top.get("similarity", 0.0)),
            needs_escalation=not bool(resolution),
        )

    def analyze(self, ticket_text: str) -> TicketAnalysis:
        classification = self.classify(ticket_text)
        raw_similar = self.find_similar(ticket_text)

        similar_tickets = [
            SimilarTicket(
                ticket_id=str(item.get("ticket_id", "")),
                title=str(item.get("title", "")),
                similarity=float(item.get("similarity", 0.0)),
                resolution=str(item.get("resolution", "")),
            )
            for item in raw_similar
        ]

        source = "fallback"
        answer = self._fallback_answer(raw_similar)

        if self.llm.available:
            try:
                answer = generate_answer_from_tickets(
                    ticket_text, raw_similar, client=self.llm
                )
                source = "llm"
            except Exception:
                answer = self._fallback_answer(raw_similar)
                source = "fallback"

        return TicketAnalysis(
            ticket_text=ticket_text,
            classification=classification,
            similar_tickets=similar_tickets,
            answer=answer,
            answer_source=source,
        )
