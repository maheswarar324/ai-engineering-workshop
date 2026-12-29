from dataclasses import FrozenInstanceError, is_dataclass

import pytest

from ai_engineering_workshop.models.evaluation_criterion_score import (
    EvaluationCriterionScore,
)
from ai_engineering_workshop.models.rubric_assessment import RubricAssessment


@pytest.fixture
def criterion_scores():
    return (
        EvaluationCriterionScore("correctness", 2, "Accurate."),
        EvaluationCriterionScore("relevance", 2, "Relevant."),
        EvaluationCriterionScore("completeness", 1, "Partially complete."),
    )


@pytest.fixture
def assessment(criterion_scores):
    return RubricAssessment(
        evaluation_id="EVAL-001",
        expected_criteria=("correctness", "relevance", "completeness"),
        criterion_scores=criterion_scores,
    )


def test_rubric_assessment_is_a_dataclass():
    assert is_dataclass(RubricAssessment)


def test_rubric_assessment_stores_all_fields(assessment, criterion_scores):
    assert assessment.evaluation_id == "EVAL-001"
    assert assessment.expected_criteria == (
        "correctness",
        "relevance",
        "completeness",
    )
    assert assessment.criterion_scores == criterion_scores


def test_rubric_assessment_is_immutable(assessment):
    with pytest.raises(FrozenInstanceError):
        assessment.evaluation_id = "EVAL-002"


def test_rubric_assessment_calculates_total_score(assessment):
    assert assessment.total_score == 5


def test_rubric_assessment_calculates_maximum_score(assessment):
    assert assessment.maximum_score == 6


def test_rubric_assessment_calculates_percentage(assessment):
    assert assessment.percentage == pytest.approx(83.333333)


def test_rubric_assessment_rejects_incomplete_assessment(criterion_scores):
    with pytest.raises(ValueError, match="Missing criteria"):
        RubricAssessment(
            evaluation_id="EVAL-001",
            expected_criteria=("correctness", "relevance", "completeness"),
            criterion_scores=criterion_scores[:2],
        )


def test_rubric_assessment_rejects_duplicate_criteria(criterion_scores):
    scores = criterion_scores + (criterion_scores[0],)

    with pytest.raises(ValueError, match="Duplicate criteria"):
        RubricAssessment(
            evaluation_id="EVAL-001",
            expected_criteria=("correctness", "relevance", "completeness"),
            criterion_scores=scores,
        )


def test_rubric_assessment_rejects_unexpected_criteria(criterion_scores):
    scores = criterion_scores + (EvaluationCriterionScore("accuracy", 2, "Accurate."),)

    with pytest.raises(ValueError, match="Unexpected criteria"):
        RubricAssessment(
            evaluation_id="EVAL-001",
            expected_criteria=("correctness", "relevance", "completeness"),
            criterion_scores=scores,
        )


def test_rubric_assessment_rejects_empty_expected_criteria():
    with pytest.raises(ValueError, match="Expected criteria cannot be empty"):
        RubricAssessment(
            evaluation_id="EVAL-001",
            expected_criteria=(),
            criterion_scores=(),
        )


def test_rubric_assessment_rejects_duplicate_expected_criteria():
    with pytest.raises(ValueError, match="Duplicate expected criteria"):
        RubricAssessment(
            evaluation_id="EVAL-001",
            expected_criteria=("correctness", "correctness"),
            criterion_scores=(
                EvaluationCriterionScore(
                    "correctness",
                    2,
                    "Accurate.",
                ),
            ),
        )


@pytest.mark.parametrize("criterion", ["", "   "])
def test_rubric_assessment_rejects_empty_expected_criteria_names(criterion):
    with pytest.raises(ValueError, match="Expected criteria"):
        RubricAssessment(
            evaluation_id="EVAL-001",
            expected_criteria=(criterion,),
            criterion_scores=(),
        )
