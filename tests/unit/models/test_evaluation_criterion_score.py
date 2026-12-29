from dataclasses import FrozenInstanceError, is_dataclass

import pytest

from ai_engineering_workshop.models.evaluation_criterion_score import (
    EvaluationCriterionScore,
)


def test_evaluation_criterion_score_stores_all_fields():
    result = EvaluationCriterionScore(
        criterion="correctness",
        score=2,
        explanation="The technical explanation is accurate.",
    )

    assert result.criterion == "correctness"
    assert result.score == 2
    assert result.explanation == "The technical explanation is accurate."


def test_evaluation_criterion_score_is_a_dataclass():
    assert is_dataclass(EvaluationCriterionScore)


def test_evaluation_criterion_score_is_immutable():
    result = EvaluationCriterionScore(
        criterion="correctness",
        score=2,
        explanation="The technical explanation is accurate.",
    )

    with pytest.raises(FrozenInstanceError):
        result.score = 1


@pytest.mark.parametrize("score", [-1, 3])
def test_evaluation_criterion_score_rejects_scores_outside_valid_range(score):
    with pytest.raises(ValueError, match="between 0 and 2"):
        EvaluationCriterionScore(
            criterion="correctness",
            score=score,
            explanation="Assessment explanation.",
        )


@pytest.mark.parametrize("score", [1.5, 1.0, True, False])
def test_evaluation_criterion_score_rejects_non_integer_scores(score):
    with pytest.raises(TypeError, match="integer"):
        EvaluationCriterionScore(
            criterion="correctness",
            score=score,
            explanation="Assessment explanation.",
        )


@pytest.mark.parametrize("criterion", ["", "   "])
def test_evaluation_criterion_score_rejects_empty_criterion(criterion):
    with pytest.raises(ValueError, match="criterion"):
        EvaluationCriterionScore(
            criterion=criterion,
            score=2,
            explanation="Accurate.",
        )


@pytest.mark.parametrize("explanation", ["", "   "])
def test_evaluation_criterion_score_rejects_empty_explanation(explanation):
    with pytest.raises(ValueError, match="explanation"):
        EvaluationCriterionScore(
            criterion="correctness",
            score=2,
            explanation=explanation,
        )
