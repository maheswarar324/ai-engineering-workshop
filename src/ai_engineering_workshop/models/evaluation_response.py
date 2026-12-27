from dataclasses import dataclass

from ai_engineering_workshop.models.generation_result import GenerationResult


@dataclass(frozen=True)
class EvaluationResponse:
    """Stores a generated response associated with an evaluation example."""

    evaluation_id: str
    generation_result: GenerationResult
