from __future__ import annotations

import os
import time
from typing import Any, Optional, Type, TypeVar

from pydantic import BaseModel
from dotenv import load_dotenv

from ai_engine.config import DEFAULT_MODEL, LLM_MAX_RETRIES, LLM_TIMEOUT_MS

T = TypeVar("T", bound=BaseModel)


class LLMUnavailableError(RuntimeError):
    """Raised when the LLM is required but no API key / client is configured."""


class LLMEmptyResponseError(RuntimeError):
    """Raised when the LLM returns neither structured data nor text."""


class LLMClient:
    """Thin wrapper around google-genai supporting text and structured outputs.

    A client instance can be injected for testing, in which case no API key or
    network access is required.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        client: Any = None,
        temperature: float = 0.0,
        timeout_ms: Optional[int] = None,
        max_retries: Optional[int] = None,
    ) -> None:
        load_dotenv()

        self.api_key = (
            api_key
            or os.getenv("GEMINI_API_KEY")
            or os.getenv("GOOGLE_API_KEY")
        )
        self.model = model or DEFAULT_MODEL
        self.temperature = temperature
        self.timeout_ms = timeout_ms if timeout_ms is not None else LLM_TIMEOUT_MS
        self.max_retries = (
            max_retries if max_retries is not None else LLM_MAX_RETRIES
        )
        self._client = client

    @property
    def available(self) -> bool:
        return self._client is not None or bool(self.api_key)

    def _ensure_client(self) -> Any:
        if self._client is not None:
            return self._client

        if not self.api_key:
            raise LLMUnavailableError(
                "No GEMINI_API_KEY found. Set it in the environment or .env file."
            )

        from google import genai
        from google.genai import types

        self._client = genai.Client(
            api_key=self.api_key,
            http_options=types.HttpOptions(timeout=self.timeout_ms),
        )
        return self._client

    def _build_config(
        self,
        system_instruction: Optional[str],
        schema: Optional[Type[BaseModel]],
    ) -> Any:
        from google.genai import types

        config: dict[str, Any] = {"temperature": self.temperature}

        if system_instruction:
            config["system_instruction"] = system_instruction

        if schema is not None:
            config["response_mime_type"] = "application/json"
            config["response_schema"] = schema

        return types.GenerateContentConfig(**config)

    def _generate(
        self,
        prompt: str,
        system_instruction: Optional[str],
        schema: Optional[Type[BaseModel]],
    ) -> Any:
        client = self._ensure_client()
        config = self._build_config(system_instruction, schema)

        last_error: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                return client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=config,
                )
            except Exception as exc:  # transient API errors are retried
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(min(2 ** attempt, 5))

        raise last_error

    def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
    ) -> str:
        response = self._generate(prompt, system_instruction, None)
        text = getattr(response, "text", None)
        if not text:
            raise LLMEmptyResponseError("The LLM returned an empty text response.")
        return text

    def generate_structured(
        self,
        prompt: str,
        schema: Type[T],
        system_instruction: Optional[str] = None,
    ) -> T:
        response = self._generate(prompt, system_instruction, schema)

        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, schema):
            return parsed
        if isinstance(parsed, dict):
            return schema.model_validate(parsed)

        text = getattr(response, "text", None)
        if not text:
            raise LLMEmptyResponseError(
                "The LLM returned no structured data and no text."
            )
        return schema.model_validate_json(text)
