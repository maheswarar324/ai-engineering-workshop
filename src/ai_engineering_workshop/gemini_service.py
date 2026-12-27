import math

from google import genai
from google.genai import types

from ai_engineering_workshop.config.model_config import GEMINI_MODEL
from ai_engineering_workshop.models.generation_result import GenerationResult


class GeminiService:
    """Provides text-generation operations using Gemini."""

    def __init__(self, client: genai.Client) -> None:
        self._client = client

    def generate_text(
        self,
        prompt: str,
        *,
        temperature: float | None = None,
        top_p: float | None = None,
        top_k: int | None = None,
        max_output_tokens: int | None = None,
        stop_sequences: list[str] | None = None,
    ) -> GenerationResult:
        """Generate text from a prompt using Gemini."""

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string.")

        self._validate_generation_parameters(
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            max_output_tokens=max_output_tokens,
            stop_sequences=stop_sequences,
        )

        config = None

        if any(
            value is not None
            for value in (
                temperature,
                top_p,
                top_k,
                max_output_tokens,
                stop_sequences,
            )
        ):
            config = types.GenerateContentConfig(
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
                max_output_tokens=max_output_tokens,
                stop_sequences=stop_sequences,
            )

        if config is None:
            response = self._client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )
        else:
            response = self._client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=config,
            )

        if response.text is None:
            raise RuntimeError("Gemini returned no text.")

        usage_metadata = response.usage_metadata

        return GenerationResult(
            text=response.text,
            prompt_token_count=(
                usage_metadata.prompt_token_count if usage_metadata else None
            ),
            candidates_token_count=(
                usage_metadata.candidates_token_count if usage_metadata else None
            ),
            thoughts_token_count=(
                usage_metadata.thoughts_token_count if usage_metadata else None
            ),
            total_token_count=(
                usage_metadata.total_token_count if usage_metadata else None
            ),
        )

    @staticmethod
    def _validate_generation_parameters(
        temperature: float | None,
        top_p: float | None,
        top_k: int | None,
        max_output_tokens: int | None,
        stop_sequences: list[str] | None,
    ) -> None:
        if temperature is not None and (
            isinstance(temperature, bool)
            or not isinstance(temperature, (int, float))
            or not math.isfinite(temperature)
            or not 0.0 <= temperature <= 2.0
        ):
            raise ValueError("temperature must be between 0.0 and 2.0.")

        if top_p is not None and (
            isinstance(top_p, bool)
            or not isinstance(top_p, (int, float))
            or not math.isfinite(top_p)
            or not 0.0 <= top_p <= 1.0
        ):
            raise ValueError("top_p must be between 0.0 and 1.0.")

        if top_k is not None and (
            isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0
        ):
            raise ValueError("top_k must be a positive integer.")

        if max_output_tokens is not None and (
            isinstance(max_output_tokens, bool)
            or not isinstance(max_output_tokens, int)
            or max_output_tokens <= 0
        ):
            raise ValueError("max_output_tokens must be a positive integer.")

        if stop_sequences is not None and (
            not isinstance(stop_sequences, list)
            or not stop_sequences
            or any(
                not isinstance(sequence, str) or not sequence.strip()
                for sequence in stop_sequences
            )
        ):
            raise ValueError(
                "stop_sequences must be a non-empty list of non-empty strings."
            )
