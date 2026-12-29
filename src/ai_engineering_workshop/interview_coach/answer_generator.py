from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser

from ai_engineering_workshop.prompts.prompt_templates import (
    create_chat_prompt,
)


class InterviewAnswerGenerator:
    """Generate model answers to technical interview questions."""

    def __init__(self, model: BaseChatModel) -> None:
        self._prompt = create_chat_prompt(
            system_message=(
                "You are an experienced software engineer "
                "helping candidates prepare for technical interviews. "
                "Provide accurate, clear and structured answers."
            ),
            human_message=(
                "Answer the following technical interview question:\n\n{question}"
            ),
        )

        self._chain = self._prompt | model | StrOutputParser()

    def generate(self, question: str) -> str:
        """Generate an answer for the supplied interview question."""

        if not question or not question.strip():
            raise ValueError("question must not be empty")

        return self._chain.invoke({"question": question})
