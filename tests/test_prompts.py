import unittest

from ai_engine.models import SimilarTicket
from ai_engine.prompts import (
    build_answer_prompt,
    build_classification_prompt,
    format_context,
    format_taxonomy,
    load_taxonomy,
)


class PromptTests(unittest.TestCase):
    def test_load_taxonomy_reads_dataset_values(self):
        taxonomy = load_taxonomy()
        self.assertIn("Network", taxonomy["category"])
        self.assertIn("Connectivity", taxonomy["subcategory"])
        self.assertIn("High", taxonomy["priority"])

    def test_format_taxonomy_renders_columns(self):
        rendered = format_taxonomy({"category": ["Network", "Hardware"]})
        self.assertIn("category: Network, Hardware", rendered)

    def test_format_context_accepts_dicts(self):
        context = format_context(
            [
                {
                    "ticket_id": "T007",
                    "title": "VPN connection error",
                    "description": "Unable to connect to company VPN",
                    "resolution": "Verify VPN configuration",
                    "similarity": 88.5,
                }
            ]
        )
        self.assertIn("Ticket ID: T007", context)
        self.assertIn("Verify VPN configuration", context)
        self.assertIn("88.5", context)

    def test_format_context_accepts_models(self):
        context = format_context(
            [
                SimilarTicket(
                    ticket_id="T001",
                    title="WiFi not working",
                    resolution="Restart router",
                    similarity=90.0,
                )
            ]
        )
        self.assertIn("T001", context)
        self.assertIn("Restart router", context)

    def test_format_context_empty(self):
        self.assertIn("no similar tickets", format_context([]))

    def test_classification_prompt_contains_ticket_and_taxonomy(self):
        prompt = build_classification_prompt(
            "My Outlook will not log in",
            {"category": ["Application"], "subcategory": ["Email"]},
        )
        self.assertIn("My Outlook will not log in", prompt)
        self.assertIn("Application", prompt)
        self.assertIn("Email", prompt)

    def test_answer_prompt_contains_query_and_context(self):
        prompt = build_answer_prompt("VPN is down", "Ticket ID: T007")
        self.assertIn("VPN is down", prompt)
        self.assertIn("Ticket ID: T007", prompt)


if __name__ == "__main__":
    unittest.main()
