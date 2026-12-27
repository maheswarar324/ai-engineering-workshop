from dataclasses import FrozenInstanceError, is_dataclass

import pytest

from ai_engineering_workshop.models.evaluation_example import (
    EvaluationExample,
)


def test_evaluation_example_stores_all_fields():
    example = EvaluationExample(
        id="EVAL-001",
        question="What is a Python decorator?",
        reference_answer="A decorator extends another function's behaviour.",
        expected_concepts=("function", "wrapper", "behaviour"),
        evaluation_criteria=("correctness", "completeness"),
    )

    assert example.id == "EVAL-001"
    assert example.question == "What is a Python decorator?"
    assert example.reference_answer == (
        "A decorator extends another function's behaviour."
    )
    assert example.expected_concepts == (
        "function",
        "wrapper",
        "behaviour",
    )
    assert example.evaluation_criteria == (
        "correctness",
        "completeness",
    )


def test_evaluation_example_is_a_dataclass():
    assert is_dataclass(EvaluationExample)


def test_evaluation_example_is_immutable():
    example = EvaluationExample(
        id="EVAL-001",
        question="What is a decorator?",
        reference_answer="A decorator modifies behaviour.",
        expected_concepts=("function",),
        evaluation_criteria=("correctness",),
    )

    with pytest.raises(FrozenInstanceError):
        example.id = "EVAL-002"
