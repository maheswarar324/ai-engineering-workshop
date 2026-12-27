from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationExample:
    """Represents a single LLM evaluation test case."""

    id: str
    question: str
    reference_answer: str
    expected_concepts: tuple[str, ...]
    evaluation_criteria: tuple[str, ...]
