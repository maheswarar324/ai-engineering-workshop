from ai_engineering_workshop.models.evaluation_response import (
    EvaluationResponse,
)
from ai_engineering_workshop.models.generation_result import GenerationResult


def test_evaluation_response_stores_evaluation_id_and_generation_result() -> None:
    # Arrange
    evaluation_id = "EVAL-001"
    generation_result = GenerationResult(
        text="A decorator wraps another function.",
        prompt_token_count=10,
        candidates_token_count=15,
        thoughts_token_count=0,
        total_token_count=25,
    )

    # Act
    response = EvaluationResponse(
        evaluation_id=evaluation_id,
        generation_result=generation_result,
    )

    # Assert
    assert response.evaluation_id == evaluation_id
    assert response.generation_result is generation_result
    assert response.generation_result.text == ("A decorator wraps another function.")
    assert response.generation_result.total_token_count == 25
