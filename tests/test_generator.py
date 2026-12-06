import unittest

from ai_engine.client import LLMClient
from ai_engine.generator import (
    classify_ticket,
    generate_answer,
    generate_answer_from_tickets,
    generate_structured_answer,
)
from ai_engine.models import AnswerOutput, ClassificationOutput
from tests.fakes import FakeGenaiClient, FakeResponse


class GeneratorTests(unittest.TestCase):
    def test_generate_answer_returns_text(self):
        fake = FakeGenaiClient([FakeResponse(text="Reset your credentials.")])
        client = LLMClient(client=fake)

        result = generate_answer("Outlook login failing", "T002", client=client)

        self.assertEqual(result, "Reset your credentials.")
        self.assertIn("Outlook login failing", fake.models.calls[0].contents)

    def test_generate_structured_answer(self):
        expected = AnswerOutput(
            answer="Verify VPN configuration",
            referenced_ticket_ids=["T007"],
            confidence=88.0,
        )
        fake = FakeGenaiClient([FakeResponse(parsed=expected)])
        client = LLMClient(client=fake)

        result = generate_structured_answer("VPN down", "T007", client=client)

        self.assertEqual(result.referenced_ticket_ids, ["T007"])

    def test_generate_answer_from_tickets_formats_context(self):
        expected = AnswerOutput(answer="Check printer connection")
        fake = FakeGenaiClient([FakeResponse(parsed=expected)])
        client = LLMClient(client=fake)

        result = generate_answer_from_tickets(
            "printer not working",
            [
                {
                    "ticket_id": "T003",
                    "title": "Printer not responding",
                    "resolution": "Check printer connection",
                    "similarity": 75.0,
                }
            ],
            client=client,
        )

        self.assertEqual(result.answer, "Check printer connection")
        prompt = fake.models.calls[0].contents
        self.assertIn("Ticket ID: T003", prompt)
        self.assertIn("Check printer connection", prompt)

    def test_classify_ticket_returns_structured_output(self):
        expected = ClassificationOutput(
            category="Network",
            subcategory="VPN",
            priority="High",
            intent="Connection Issue",
            confidence=90.0,
        )
        fake = FakeGenaiClient([FakeResponse(parsed=expected)])
        client = LLMClient(client=fake)

        result = classify_ticket(
            "VPN connection error",
            client=client,
            taxonomy={"category": ["Network"], "subcategory": ["VPN"]},
        )

        self.assertIsInstance(result, ClassificationOutput)
        self.assertEqual(result.category, "Network")


if __name__ == "__main__":
    unittest.main()
