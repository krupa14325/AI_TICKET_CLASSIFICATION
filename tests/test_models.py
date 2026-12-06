import unittest

from pydantic import ValidationError

from ai_engine.models import (
    AnswerOutput,
    ClassificationOutput,
    SimilarTicket,
    TicketAnalysis,
)


class ModelTests(unittest.TestCase):
    def test_classification_output_valid(self):
        output = ClassificationOutput(
            category="Network",
            subcategory="VPN",
            priority="High",
            intent="Connection Issue",
            confidence=91.5,
        )
        self.assertEqual(output.category, "Network")
        self.assertEqual(output.rationale, "")

    def test_classification_confidence_bounds(self):
        with self.assertRaises(ValidationError):
            ClassificationOutput(
                category="Network",
                subcategory="VPN",
                priority="High",
                intent="Connection Issue",
                confidence=150,
            )

    def test_similar_ticket_defaults(self):
        ticket = SimilarTicket(ticket_id="T001")
        self.assertEqual(ticket.title, "")
        self.assertEqual(ticket.similarity, 0.0)

    def test_answer_output_defaults(self):
        answer = AnswerOutput(answer="Do X")
        self.assertEqual(answer.referenced_ticket_ids, [])
        self.assertFalse(answer.needs_escalation)

    def test_ticket_analysis_round_trip(self):
        analysis = TicketAnalysis(
            ticket_text="VPN down",
            classification=ClassificationOutput(
                category="Network",
                subcategory="VPN",
                priority="High",
                intent="Connection Issue",
                confidence=80,
            ),
            similar_tickets=[SimilarTicket(ticket_id="T007")],
            answer=AnswerOutput(answer="Verify VPN configuration"),
        )
        dumped = analysis.model_dump()
        self.assertEqual(dumped["classification"]["category"], "Network")
        self.assertEqual(dumped["answer_source"], "llm")


if __name__ == "__main__":
    unittest.main()
