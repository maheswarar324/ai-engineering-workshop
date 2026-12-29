from dataclasses import dataclass

from ai_engineering_workshop.models.evaluation_criterion_score import (
    EvaluationCriterionScore,
)


@dataclass(frozen=True)
class RubricAssessment:
    evaluation_id: str
    expected_criteria: tuple[str, ...]
    criterion_scores: tuple[EvaluationCriterionScore, ...]

    def __post_init__(self) -> None:
        if not self.expected_criteria:
            raise ValueError("Expected criteria cannot be empty.")

        if any(
            not criterion or not criterion.strip()
            for criterion in self.expected_criteria
        ):
            raise ValueError("Expected criteria must not contain empty values.")

        if len(self.expected_criteria) != len(set(self.expected_criteria)):
            raise ValueError("Duplicate expected criteria are not allowed.")

        expected = set(self.expected_criteria)
        assessed = [result.criterion for result in self.criterion_scores]
        assessed_set = set(assessed)

        if len(assessed) != len(assessed_set):
            raise ValueError("Duplicate criteria are not allowed.")

        unexpected_criteria = assessed_set - expected

        if unexpected_criteria:
            raise ValueError(
                f"Unexpected criteria: {', '.join(sorted(unexpected_criteria))}"
            )

        missing_criteria = expected - assessed_set

        if missing_criteria:
            raise ValueError(f"Missing criteria: {', '.join(sorted(missing_criteria))}")

    @property
    def total_score(self) -> int:
        return sum(result.score for result in self.criterion_scores)

    @property
    def maximum_score(self) -> int:
        return len(self.expected_criteria) * 2

    @property
    def percentage(self) -> float:
        return self.total_score / self.maximum_score * 100
