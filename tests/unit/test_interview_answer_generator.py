import pytest
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from ai_engineering_workshop.interview_coach.answer_generator import (
    InterviewAnswerGenerator,
)


def test_generate_returns_string():
    # Arrange
    expected_answer = (
        "Dependency injection is a design pattern "
        "where dependencies are supplied to an object."
    )

    fake_model = RunnableLambda(lambda prompt_value: AIMessage(content=expected_answer))

    generator = InterviewAnswerGenerator(fake_model)

    # Act
    result = generator.generate("Explain dependency injection.")

    # Assert
    assert result == expected_answer
    assert isinstance(result, str)


@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
    ],
)
def test_generate_rejects_empty_question(question):
    fake_model = RunnableLambda(lambda prompt_value: AIMessage(content="Some answer"))

    generator = InterviewAnswerGenerator(fake_model)

    with pytest.raises(ValueError, match="question must not be empty"):
        generator.generate(question)


def test_generate_propagates_model_invocation_error():
    def raise_error(prompt_value):
        raise RuntimeError("Model invocation failed")

    fake_model = RunnableLambda(raise_error)
    generator = InterviewAnswerGenerator(fake_model)

    with pytest.raises(RuntimeError, match="Model invocation failed"):
        generator.generate("Explain dependency injection.")
