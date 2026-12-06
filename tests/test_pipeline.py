import unittest

from ai_engine.models import AnswerOutput
from ai_engine.pipeline import TicketAssistant
from tests.fakes import FakeLLM


class FakeClassifier:
    def __init__(self, result=None):
        self._result = result or {
            "category": "Network",
            "subcategory": "VPN",
            "priority": "High",
            "intent": "Connection Issue",
            "confidence": 84.0,
        }
        self.calls = []

    def classify(self, ticket_text):
        self.calls.append(ticket_text)
        return self._result


class FakeSimilarity:
    def __init__(self, results=None):
        self._results = results if results is not None else [
            {
                "ticket_id": "T007",
                "title": "VPN connection error",
                "description": "Unable to connect to company VPN",
                "category": "Network",
                "resolution": "Verify VPN configuration",
                "similarity": 92.0,
            }
        ]
        self.calls = []

    def find_similar(self, ticket_text, top_k=3):
        self.calls.append((ticket_text, top_k))
        return self._results


class PipelineTests(unittest.TestCase):
    def _assistant(self, similarity=None, llm=None):
        return TicketAssistant(
            classifier=FakeClassifier(),
            similarity=similarity or FakeSimilarity(),
            llm=llm if llm is not None else FakeLLM(),
        )

    def test_analyze_uses_llm_when_available(self):
        llm = FakeLLM(
            answer=AnswerOutput(
                answer="Verify your VPN configuration.",
                referenced_ticket_ids=["T007"],
                confidence=88.0,
            )
        )
        result = self._assistant(llm=llm).analyze("My VPN is not connecting")

        self.assertEqual(result.answer_source, "llm")
        self.assertEqual(result.answer.answer, "Verify your VPN configuration.")
        self.assertEqual(result.classification.category, "Network")
        self.assertEqual(result.similar_tickets[0].ticket_id, "T007")
        self.assertEqual(len(llm.calls), 1)

    def test_analyze_falls_back_when_llm_unavailable(self):
        llm = FakeLLM(available=False)
        result = self._assistant(llm=llm).analyze("My VPN is not connecting")

        self.assertEqual(result.answer_source, "fallback")
        self.assertIn("T007", result.answer.answer)
        self.assertIn("Verify VPN configuration", result.answer.answer)
        self.assertEqual(llm.calls, [])

    def test_analyze_falls_back_when_llm_errors(self):
        llm = FakeLLM(error=RuntimeError("boom"))
        result = self._assistant(llm=llm).analyze("My VPN is not connecting")

        self.assertEqual(result.answer_source, "fallback")
        self.assertIn("Verify VPN configuration", result.answer.answer)

    def test_analyze_with_no_similar_tickets_escalates(self):
        llm = FakeLLM(available=False)
        result = self._assistant(
            similarity=FakeSimilarity(results=[]), llm=llm
        ).analyze("Something unheard of")

        self.assertTrue(result.answer.needs_escalation)
        self.assertEqual(result.similar_tickets, [])

    def test_top_k_is_forwarded(self):
        similarity = FakeSimilarity()
        TicketAssistant(
            classifier=FakeClassifier(),
            similarity=similarity,
            llm=FakeLLM(),
            top_k=5,
        ).find_similar("any ticket")
        self.assertEqual(similarity.calls[0][1], 5)


if __name__ == "__main__":
    unittest.main()
