import pytest
from langchain_core.exceptions import OutputParserException
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from ai_engineering_workshop.interview_coach.candidate_answer_evaluator import (
    CandidateAnswerEvaluator,
)
from ai_engineering_workshop.models.evaluation_criterion_score import (
    EvaluationCriterionScore,
)
from ai_engineering_workshop.models.rubric_assessment import RubricAssessment


def test_evaluate_returns_rubric_assessment():
    # Arrange
    expected_criteria = (
        "Conceptual understanding",
        "Technical accuracy",
    )

    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(
            content=(
                '{"criterion_scores": ['
                '{"criterion": "Conceptual understanding", '
                '"score": 2, '
                '"explanation": "Clearly explains the underlying concept."},'
                '{"criterion": "Technical accuracy", '
                '"score": 1, '
                '"explanation": "Mostly correct but lacks technical detail."}'
                "]}"
            )
        )
    )

    evaluator = CandidateAnswerEvaluator(fake_model)

    # Act
    result = evaluator.evaluate(
        evaluation_id="evaluation-001",
        question="Explain dependency injection.",
        candidate_answer="Dependency injection supplies dependencies externally.",
        expected_criteria=expected_criteria,
    )

    # Assert
    assert isinstance(result, RubricAssessment)
    assert result.evaluation_id == "evaluation-001"
    assert result.expected_criteria == expected_criteria

    assert result.criterion_scores == (
        EvaluationCriterionScore(
            criterion="Conceptual understanding",
            score=2,
            explanation="Clearly explains the underlying concept.",
        ),
        EvaluationCriterionScore(
            criterion="Technical accuracy",
            score=1,
            explanation="Mostly correct but lacks technical detail.",
        ),
    )

    assert result.total_score == 3
    assert result.maximum_score == 4
    assert result.percentage == 75.0


@pytest.mark.parametrize(
    "question, candidate_answer, expected_criteria, error_message",
    [
        (
            "   ",
            "A valid answer",
            ("Technical accuracy",),
            "question must not be empty",
        ),
        (
            "Explain dependency injection.",
            "   ",
            ("Technical accuracy",),
            "candidate_answer must not be empty",
        ),
        (
            "Explain dependency injection.",
            "A valid answer",
            (),
            "expected_criteria must not be empty",
        ),
    ],
)
def test_evaluate_rejects_invalid_inputs(
    question,
    candidate_answer,
    expected_criteria,
    error_message,
):
    def fail_if_invoked(prompt_value):
        raise AssertionError("Model should not be invoked for invalid input.")

    evaluator = CandidateAnswerEvaluator(RunnableLambda(fail_if_invoked))

    with pytest.raises(ValueError, match=error_message):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question=question,
            candidate_answer=candidate_answer,
            expected_criteria=expected_criteria,
        )


@pytest.mark.parametrize(
    "expected_criteria, error_message",
    [
        (
            ("Technical accuracy", ""),
            "expected_criteria must not contain empty values",
        ),
        (
            ("Technical accuracy", "   "),
            "expected_criteria must not contain empty values",
        ),
        (
            ("Technical accuracy", "Technical accuracy"),
            "Duplicate expected criteria are not allowed",
        ),
    ],
)
def test_evaluate_rejects_invalid_expected_criteria_before_model_invocation(
    expected_criteria,
    error_message,
):
    def fail_if_invoked(prompt_value):
        raise AssertionError("Model should not be invoked for invalid criteria.")

    evaluator = CandidateAnswerEvaluator(RunnableLambda(fail_if_invoked))

    with pytest.raises(ValueError, match=error_message):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question="Explain dependency injection.",
            candidate_answer="Dependencies are supplied externally.",
            expected_criteria=expected_criteria,
        )


def test_evaluate_rejects_missing_criteria():
    # Arrange
    expected_criteria = (
        "Conceptual understanding",
        "Technical accuracy",
    )

    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(
            content=(
                '{"criterion_scores": ['
                '{"criterion": "Conceptual understanding", '
                '"score": 2, '
                '"explanation": "Clearly explains the underlying concept."}'
                "]}"
            )
        )
    )

    evaluator = CandidateAnswerEvaluator(fake_model)

    # Act & Assert
    with pytest.raises(ValueError):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question="Explain dependency injection.",
            candidate_answer="Dependency injection supplies dependencies externally.",
            expected_criteria=expected_criteria,
        )


def test_evaluate_rejects_duplicate_criteria():
    # Arrange
    expected_criteria = (
        "Conceptual understanding",
        "Technical accuracy",
    )

    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(
            content=(
                '{"criterion_scores": ['
                '{"criterion": "Conceptual understanding", '
                '"score": 2, '
                '"explanation": "Clearly explains the underlying concept."},'
                '{"criterion": "Conceptual understanding", '
                '"score": 1, '
                '"explanation": "Partially explains the underlying concept."}'
                "]}"
            )
        )
    )

    evaluator = CandidateAnswerEvaluator(fake_model)

    # Act & Assert
    with pytest.raises(ValueError):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question="Explain dependency injection.",
            candidate_answer="Dependency injection supplies dependencies externally.",
            expected_criteria=expected_criteria,
        )


def test_evaluate_rejects_unexpected_criteria():
    # Arrange
    expected_criteria = (
        "Conceptual understanding",
        "Technical accuracy",
    )

    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(
            content=(
                '{"criterion_scores": ['
                '{"criterion": "Conceptual understanding", '
                '"score": 2, '
                '"explanation": "Clearly explains the underlying concept."},'
                '{"criterion": "Communication skills", '
                '"score": 2, '
                '"explanation": "Explains the answer clearly."}'
                "]}"
            )
        )
    )

    evaluator = CandidateAnswerEvaluator(fake_model)

    # Act & Assert
    with pytest.raises(ValueError):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question="Explain dependency injection.",
            candidate_answer="Dependency injection supplies dependencies externally.",
            expected_criteria=expected_criteria,
        )


def test_evaluate_propagates_malformed_model_output():
    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(content="This is not valid JSON")
    )

    evaluator = CandidateAnswerEvaluator(fake_model)

    with pytest.raises(OutputParserException):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question="Explain dependency injection.",
            candidate_answer="Dependencies are supplied externally.",
            expected_criteria=("Technical accuracy",),
        )


def test_evaluate_propagates_model_invocation_failure():
    def fail_model(prompt_value):
        raise RuntimeError("Model invocation failed")

    fake_model = RunnableLambda(fail_model)

    evaluator = CandidateAnswerEvaluator(fake_model)

    with pytest.raises(RuntimeError, match="Model invocation failed"):
        evaluator.evaluate(
            evaluation_id="evaluation-001",
            question="Explain dependency injection.",
            candidate_answer="Dependencies are supplied externally.",
            expected_criteria=("Technical accuracy",),
        )
