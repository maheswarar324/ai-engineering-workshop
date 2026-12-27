from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationCriterionScore:
    criterion: str
    score: int
    explanation: str

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 2:
            raise ValueError("Score must be between 0 and 2.")
