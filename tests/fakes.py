from __future__ import annotations

from types import SimpleNamespace


class FakeResponse:
    def __init__(self, text=None, parsed=None):
        self.text = text
        self.parsed = parsed


class FakeModels:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def generate_content(self, model, contents, config=None):
        self.calls.append(
            SimpleNamespace(model=model, contents=contents, config=config)
        )
        return self._responses.pop(0)


class FakeGenaiClient:
    def __init__(self, responses):
        self.models = FakeModels(responses)


class FakeLLM:
    def __init__(self, available=True, answer=None, error=None):
        self._available = available
        self._answer = answer
        self._error = error
        self.calls = []

    @property
    def available(self):
        return self._available

    def generate_structured(self, prompt, schema, system_instruction=None):
        self.calls.append(
            SimpleNamespace(
                prompt=prompt,
                schema=schema,
                system_instruction=system_instruction,
            )
        )
        if self._error is not None:
            raise self._error
        if self._answer is not None:
            return self._answer
        return schema(
            answer="fake answer",
            referenced_ticket_ids=[],
            confidence=50.0,
            needs_escalation=False,
        )
