from pydantic import BaseModel, Field, field_validator


class CriterionScoreResponse(BaseModel):
    """Structured evaluation result for one criterion."""

    criterion: str = Field(min_length=1)
    score: int = Field(ge=0, le=2)
    explanation: str = Field(min_length=1)

    @field_validator("criterion", "explanation")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be empty.")

        return value


class CandidateAnswerEvaluationResponse(BaseModel):
    """Structured evaluation response containing criterion scores."""

    criterion_scores: list[CriterionScoreResponse]
