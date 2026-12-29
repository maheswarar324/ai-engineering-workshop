from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationCriterionScore:
    criterion: str
    score: int
    explanation: str

    def __post_init__(self) -> None:
        if not self.criterion or not self.criterion.strip():
            raise ValueError("criterion must not be empty.")

        if isinstance(self.score, bool) or not isinstance(self.score, int):
            raise TypeError("Score must be an integer.")

        if not 0 <= self.score <= 2:
            raise ValueError("Score must be between 0 and 2.")

        if not self.explanation or not self.explanation.strip():
            raise ValueError("explanation must not be empty.")
