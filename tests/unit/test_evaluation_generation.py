from unittest.mock import MagicMock

from ai_engineering_workshop.evaluation.dataset import EVALUATION_DATASET
from ai_engineering_workshop.gemini_service import GeminiService
from ai_engineering_workshop.models.evaluation_response import (
    EvaluationResponse,
)
from ai_engineering_workshop.models.generation_result import GenerationResult


def test_generate_evaluation_response_uses_question_only() -> None:
    # Arrange
    example = EVALUATION_DATASET[0]

    generation_result = GenerationResult(
        text="A decorator wraps another function to extend its behaviour.",
        prompt_token_count=10,
        candidates_token_count=15,
        thoughts_token_count=0,
        total_token_count=25,
    )

    mock_service = MagicMock(spec=GeminiService)
    mock_service.generate_text.return_value = generation_result

    # Act
    from ai_engineering_workshop.evaluation.generation import (
        generate_evaluation_response,
    )

    response = generate_evaluation_response(example, mock_service)

    # Assert
    assert isinstance(response, EvaluationResponse)
    assert response.evaluation_id == example.id
    assert response.generation_result is generation_result

    mock_service.generate_text.assert_called_once_with(
        example.question,
        temperature=0.0,
    )
