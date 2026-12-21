from dataclasses import is_dataclass

from ai_engineering_workshop.models.generation_result import GenerationResult


def test_generation_result_stores_text_and_token_counts():
    result = GenerationResult(
        text="Microservices are independently deployable services.",
        prompt_token_count=12,
        candidates_token_count=85,
        total_token_count=97,
    )

    assert result.text == "Microservices are independently deployable services."
    assert result.prompt_token_count == 12
    assert result.candidates_token_count == 85
    assert result.total_token_count == 97


def test_generation_result_allows_missing_token_counts():
    result = GenerationResult(text="Generated response")

    assert result.text == "Generated response"
    assert result.prompt_token_count is None
    assert result.candidates_token_count is None
    assert result.total_token_count is None


def test_generation_result_is_a_dataclass():
    assert is_dataclass(GenerationResult)
