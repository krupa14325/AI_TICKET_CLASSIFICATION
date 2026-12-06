import os
import unittest
from unittest import mock

from ai_engine.client import (
    LLMClient,
    LLMEmptyResponseError,
    LLMUnavailableError,
)
from ai_engine.models import AnswerOutput
from tests.fakes import FakeGenaiClient, FakeResponse


class LLMClientTests(unittest.TestCase):
    def test_generate_text_returns_response_text(self):
        fake = FakeGenaiClient([FakeResponse(text="hello world")])
        client = LLMClient(client=fake, model="test-model")

        result = client.generate_text("prompt", system_instruction="sys")

        self.assertEqual(result, "hello world")
        call = fake.models.calls[0]
        self.assertEqual(call.model, "test-model")
        self.assertEqual(call.contents, "prompt")
        self.assertEqual(call.config.system_instruction, "sys")

    def test_generate_structured_uses_parsed_instance(self):
        expected = AnswerOutput(answer="grounded", confidence=70.0)
        fake = FakeGenaiClient([FakeResponse(parsed=expected)])
        client = LLMClient(client=fake)

        result = client.generate_structured("prompt", AnswerOutput)

        self.assertIs(result, expected)
        call = fake.models.calls[0]
        self.assertEqual(call.config.response_mime_type, "application/json")
        self.assertIs(call.config.response_schema, AnswerOutput)

    def test_generate_structured_parses_json_text(self):
        fake = FakeGenaiClient(
            [FakeResponse(text='{"answer": "from json", "confidence": 42}')]
        )
        client = LLMClient(client=fake)

        result = client.generate_structured("prompt", AnswerOutput)

        self.assertEqual(result.answer, "from json")
        self.assertEqual(result.confidence, 42)

    def test_generate_structured_parses_dict(self):
        fake = FakeGenaiClient([FakeResponse(parsed={"answer": "from dict"})])
        client = LLMClient(client=fake)

        result = client.generate_structured("prompt", AnswerOutput)

        self.assertEqual(result.answer, "from dict")

    def test_empty_response_raises(self):
        fake = FakeGenaiClient([FakeResponse(text=None)])
        client = LLMClient(client=fake)

        with self.assertRaises(LLMEmptyResponseError):
            client.generate_text("prompt")

    def test_no_api_key_is_unavailable(self):
        with mock.patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "", "GOOGLE_API_KEY": ""},
        ):
            client = LLMClient(api_key="")
            self.assertFalse(client.available)
            with self.assertRaises(LLMUnavailableError):
                client.generate_text("prompt")


if __name__ == "__main__":
    unittest.main()
