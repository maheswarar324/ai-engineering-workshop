import pytest
from pydantic import ValidationError

from ai_engineering_workshop.interview_coach.answer_evaluation import (
    CandidateAnswerEvaluationResponse,
    CriterionScoreResponse,
)


def test_criterion_score_response_accepts_valid_score():
    result = CriterionScoreResponse(
        criterion="Technical accuracy",
        score=2,
        explanation="The explanation is technically correct.",
    )

    assert result.criterion == "Technical accuracy"
    assert result.score == 2
    assert result.explanation == "The explanation is technically correct."


@pytest.mark.parametrize("score", [-1, 3])
def test_criterion_score_response_rejects_invalid_score(score):
    with pytest.raises(ValidationError):
        CriterionScoreResponse(
            criterion="Technical accuracy",
            score=score,
            explanation="Invalid score.",
        )


def test_candidate_answer_evaluation_response_accepts_criterion_scores():
    result = CandidateAnswerEvaluationResponse(
        criterion_scores=[
            CriterionScoreResponse(
                criterion="Conceptual understanding",
                score=2,
                explanation="Clearly explains the concept.",
            ),
            CriterionScoreResponse(
                criterion="Technical accuracy",
                score=1,
                explanation="Mostly correct.",
            ),
        ]
    )

    assert len(result.criterion_scores) == 2
    assert result.criterion_scores[0].score == 2
    assert result.criterion_scores[1].score == 1


@pytest.mark.parametrize("criterion", ["", "   "])
def test_criterion_score_response_rejects_empty_criterion(criterion):
    with pytest.raises(ValidationError):
        CriterionScoreResponse(
            criterion=criterion,
            score=2,
            explanation="Accurate.",
        )


@pytest.mark.parametrize("explanation", ["", "   "])
def test_criterion_score_response_rejects_empty_explanation(explanation):
    with pytest.raises(ValidationError):
        CriterionScoreResponse(
            criterion="Technical accuracy",
            score=2,
            explanation=explanation,
        )
