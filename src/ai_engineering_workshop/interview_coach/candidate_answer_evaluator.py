from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import PydanticOutputParser

from ai_engineering_workshop.interview_coach.answer_evaluation import (
    CandidateAnswerEvaluationResponse,
)
from ai_engineering_workshop.models.evaluation_criterion_score import (
    EvaluationCriterionScore,
)
from ai_engineering_workshop.models.rubric_assessment import RubricAssessment
from ai_engineering_workshop.prompts.prompt_templates import (
    create_chat_prompt,
)


class CandidateAnswerEvaluator:
    """Evaluate candidate answers against predefined interview criteria."""

    def __init__(self, model: BaseChatModel) -> None:
        self._parser = PydanticOutputParser(
            pydantic_object=CandidateAnswerEvaluationResponse
        )

        self._prompt = create_chat_prompt(
            system_message=(
                "You are an experienced technical interviewer. "
                "Evaluate the candidate's answer against the supplied criteria. "
                "For each criterion, assign a score between 0 and 2. "
                "A score of 0 means the criterion is not demonstrated. "
                "A score of 1 means it is partially demonstrated. "
                "A score of 2 means it is clearly demonstrated. "
                "Provide a concise explanation supporting each score. "
                "Evaluate only what the candidate has demonstrated. "
                "Assess every supplied criterion exactly once."
            ),
            human_message=(
                "Interview question:\n{question}\n\n"
                "Candidate answer:\n{candidate_answer}\n\n"
                "Evaluation criteria:\n{expected_criteria}\n\n"
                "{format_instructions}"
            ),
        )

        self._chain = self._prompt | model | self._parser

    def evaluate(
        self,
        evaluation_id: str,
        question: str,
        candidate_answer: str,
        expected_criteria: tuple[str, ...],
    ) -> RubricAssessment:
        """Evaluate a candidate answer and return a rubric assessment."""

        if not question or not question.strip():
            raise ValueError("question must not be empty")

        if not candidate_answer or not candidate_answer.strip():
            raise ValueError("candidate_answer must not be empty")

        if not expected_criteria:
            raise ValueError("expected_criteria must not be empty")

        if any(
            not criterion or not criterion.strip() for criterion in expected_criteria
        ):
            raise ValueError("expected_criteria must not contain empty values")

        if len(expected_criteria) != len(set(expected_criteria)):
            raise ValueError("Duplicate expected criteria are not allowed")

        response = self._chain.invoke(
            {
                "question": question,
                "candidate_answer": candidate_answer,
                "expected_criteria": "\n".join(
                    f"- {criterion}" for criterion in expected_criteria
                ),
                "format_instructions": self._parser.get_format_instructions(),
            }
        )

        criterion_scores = tuple(
            EvaluationCriterionScore(
                criterion=result.criterion,
                score=result.score,
                explanation=result.explanation,
            )
            for result in response.criterion_scores
        )

        return RubricAssessment(
            evaluation_id=evaluation_id,
            expected_criteria=expected_criteria,
            criterion_scores=criterion_scores,
        )
