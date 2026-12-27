from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder,
    PromptTemplate,
)


def create_text_prompt(template: str) -> PromptTemplate:
    """Create a reusable text prompt template."""

    return PromptTemplate.from_template(template)


def create_chat_prompt(
    *,
    system_message: str,
    human_message: str,
) -> ChatPromptTemplate:
    """Create a chat prompt with system and human messages."""

    return ChatPromptTemplate.from_messages(
        [
            ("system", system_message),
            ("human", human_message),
        ]
    )


def create_chat_prompt_with_history(
    *,
    system_message: str,
    human_message: str,
) -> ChatPromptTemplate:
    """Create a chat prompt that accepts conversation history."""

    return ChatPromptTemplate.from_messages(
        [
            ("system", system_message),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", human_message),
        ]
    )
