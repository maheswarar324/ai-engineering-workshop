from unittest.mock import MagicMock

import pytest
from google.genai import types

from ai_engineering_workshop.config.model_config import GEMINI_MODEL
from ai_engineering_workshop.gemini_service import GeminiService
from ai_engineering_workshop.models.generation_result import GenerationResult


def test_generate_text_returns_generated_response_with_token_usage() -> None:
    # Arrange
    prompt = "Explain what a Large Language Model is."
    expected_text = "A Large Language Model is an AI model trained on text."

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = expected_text

    mock_response.usage_metadata.prompt_token_count = 12
    mock_response.usage_metadata.candidates_token_count = 85
    mock_response.usage_metadata.thoughts_token_count = 25
    mock_response.usage_metadata.total_token_count = 97

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act
    result = service.generate_text(prompt)

    # Assert
    assert isinstance(result, GenerationResult)
    assert result.text == expected_text
    assert result.prompt_token_count == 12
    assert result.candidates_token_count == 85
    assert result.thoughts_token_count == 25
    assert result.total_token_count == 97

    mock_client.models.generate_content.assert_called_once_with(
        model=GEMINI_MODEL,
        contents=prompt,
    )


def test_generate_text_raises_error_when_response_text_is_none() -> None:
    # Arrange
    prompt = "Explain what a Large Language Model is."

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = None

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act & Assert
    with pytest.raises(
        RuntimeError,
        match="Gemini returned no text.",
    ):
        service.generate_text(prompt)


def test_generate_text_propagates_client_exception() -> None:
    # Arrange
    prompt = "Explain what a Large Language Model is."
    expected_error = RuntimeError("Simulated Gemini API failure.")

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = expected_error

    service = GeminiService(mock_client)

    # Act & Assert
    with pytest.raises(RuntimeError, match="Simulated Gemini API failure."):
        service.generate_text(prompt)


def test_generate_text_sends_different_prompts_independently() -> None:
    # Arrange
    first_prompt = "Explain tokens."
    second_prompt = "Explain context windows."

    first_response = MagicMock()
    first_response.text = "Tokens are units of text processed by a model."
    first_response.usage_metadata = None

    second_response = MagicMock()
    second_response.text = "Context windows define the model's input capacity."
    second_response.usage_metadata = None

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        first_response,
        second_response,
    ]

    service = GeminiService(mock_client)

    # Act
    first_result = service.generate_text(first_prompt)
    second_result = service.generate_text(second_prompt)

    # Assert
    assert first_result.text == first_response.text
    assert second_result.text == second_response.text

    assert first_result.prompt_token_count is None
    assert second_result.prompt_token_count is None

    assert mock_client.models.generate_content.call_count == 2

    assert mock_client.models.generate_content.call_args_list[0].kwargs == {
        "model": GEMINI_MODEL,
        "contents": first_prompt,
    }

    assert mock_client.models.generate_content.call_args_list[1].kwargs == {
        "model": GEMINI_MODEL,
        "contents": second_prompt,
    }


def test_generate_text_propagates_exception_without_retrying() -> None:
    # Arrange
    prompt = "Explain LLM inference."
    mock_client = MagicMock()

    mock_client.models.generate_content.side_effect = RuntimeError(
        "Simulated API failure."
    )

    service = GeminiService(mock_client)

    # Act & Assert
    with pytest.raises(RuntimeError, match="Simulated API failure."):
        service.generate_text(prompt)

    # Verify that the service does not retry automatically.
    mock_client.models.generate_content.assert_called_once_with(
        model=GEMINI_MODEL,
        contents=prompt,
    )


def test_generate_text_uses_default_generation_configuration() -> None:
    # Arrange
    prompt = "Explain LLM inference."

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "LLM inference is the process of generating output."
    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act
    result = service.generate_text(prompt)

    # Assert
    assert result.text == mock_response.text
    assert result.prompt_token_count is None
    assert result.candidates_token_count is None
    assert result.total_token_count is None

    mock_client.models.generate_content.assert_called_once_with(
        model=GEMINI_MODEL,
        contents=prompt,
    )


def test_generate_text_passes_all_generation_parameters() -> None:
    # Arrange
    prompt = "Explain LLM inference."

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "Generated explanation."
    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act
    result = service.generate_text(
        prompt,
        temperature=0.7,
        top_p=0.9,
        top_k=40,
        max_output_tokens=500,
        stop_sequences=["END", "STOP"],
    )

    # Assert
    assert result.text == mock_response.text
    assert result.prompt_token_count is None

    mock_client.models.generate_content.assert_called_once()

    call_kwargs = mock_client.models.generate_content.call_args.kwargs

    assert call_kwargs["model"] == GEMINI_MODEL
    assert call_kwargs["contents"] == prompt

    config = call_kwargs["config"]

    assert isinstance(config, types.GenerateContentConfig)
    assert config.temperature == 0.7
    assert config.top_p == 0.9
    assert config.top_k == 40
    assert config.max_output_tokens == 500
    assert config.stop_sequences == ["END", "STOP"]


def test_generate_text_supports_partial_generation_configuration() -> None:
    # Arrange
    prompt = "Explain context windows."

    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "A context window limits the input and output."
    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act
    result = service.generate_text(
        prompt,
        temperature=0.2,
        max_output_tokens=200,
    )

    # Assert
    assert result.text == mock_response.text
    assert result.prompt_token_count is None

    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    config = call_kwargs["config"]

    assert config.temperature == 0.2
    assert config.max_output_tokens == 200

    assert config.top_p is None
    assert config.top_k is None
    assert config.stop_sequences is None


@pytest.mark.parametrize(
    ("parameters", "expected_error"),
    [
        ({"temperature": -0.1}, "temperature must be between 0.0 and 2.0."),
        ({"temperature": 2.1}, "temperature must be between 0.0 and 2.0."),
        ({"temperature": float("nan")}, "temperature must be between 0.0 and 2.0."),
        ({"top_p": -0.1}, "top_p must be between 0.0 and 1.0."),
        ({"top_p": 1.1}, "top_p must be between 0.0 and 1.0."),
        ({"top_k": 0}, "top_k must be a positive integer."),
        ({"top_k": -1}, "top_k must be a positive integer."),
        ({"top_k": 1.5}, "top_k must be a positive integer."),
        ({"max_output_tokens": 0}, "max_output_tokens must be a positive integer."),
        ({"max_output_tokens": -10}, "max_output_tokens must be a positive integer."),
        ({"max_output_tokens": 1.5}, "max_output_tokens must be a positive integer."),
        (
            {"stop_sequences": []},
            "stop_sequences must be a non-empty list of non-empty strings.",
        ),
        (
            {"stop_sequences": [""]},
            "stop_sequences must be a non-empty list of non-empty strings.",
        ),
        (
            {"stop_sequences": ["END", 123]},
            "stop_sequences must be a non-empty list of non-empty strings.",
        ),
    ],
)
def test_generate_text_rejects_invalid_generation_parameters(
    parameters: dict[str, object],
    expected_error: str,
) -> None:
    # Arrange
    mock_client = MagicMock()
    service = GeminiService(mock_client)

    # Act & Assert
    with pytest.raises(ValueError, match=expected_error):
        service.generate_text("Explain LLMs.", **parameters)

    # Invalid configuration must not reach Gemini.
    mock_client.models.generate_content.assert_not_called()


def test_generate_text_accepts_valid_boundary_values() -> None:
    # Arrange
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "Generated explanation."
    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act
    result = service.generate_text(
        "Explain LLMs.",
        temperature=0.0,
        top_p=1.0,
        top_k=1,
        max_output_tokens=1,
        stop_sequences=["END"],
    )

    # Assert
    assert result.text == "Generated explanation."
    assert result.prompt_token_count is None

    config = mock_client.models.generate_content.call_args.kwargs["config"]

    assert config.temperature == 0.0
    assert config.top_p == 1.0
    assert config.top_k == 1
    assert config.max_output_tokens == 1
    assert config.stop_sequences == ["END"]


def test_generate_text_handles_missing_usage_metadata() -> None:
    # Arrange
    mock_client = MagicMock()
    mock_response = MagicMock()

    mock_response.text = "Generated explanation."
    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = mock_response

    service = GeminiService(mock_client)

    # Act
    result = service.generate_text("Explain LLMs.")

    # Assert
    assert isinstance(result, GenerationResult)
    assert result.text == "Generated explanation."
    assert result.prompt_token_count is None
    assert result.candidates_token_count is None
    assert result.thoughts_token_count is None
    assert result.total_token_count is None
