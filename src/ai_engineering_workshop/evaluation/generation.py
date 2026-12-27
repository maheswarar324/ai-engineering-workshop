from ai_engineering_workshop.gemini_service import GeminiService
from ai_engineering_workshop.models.evaluation_example import (
    EvaluationExample,
)
from ai_engineering_workshop.models.evaluation_response import (
    EvaluationResponse,
)


def generate_evaluation_response(
    example: EvaluationExample,
    gemini_service: GeminiService,
) -> EvaluationResponse:
    """Generate a Gemini response for an evaluation example."""

    generation_result = gemini_service.generate_text(
        example.question,
        temperature=0.0,
    )

    return EvaluationResponse(
        evaluation_id=example.id,
        generation_result=generation_result,
    )
