from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from ai_engineering_workshop.prompts.prompt_templates import (
    create_chat_prompt,
    create_chat_prompt_with_history,
    create_text_prompt,
)


def test_create_text_prompt():
    template = create_text_prompt("Explain {concept} with an example.")

    result = template.format(concept="decorators")

    assert result == "Explain decorators with an example."


def test_create_chat_prompt():
    template = create_chat_prompt(
        system_message="You are a Python tutor.",
        human_message="Explain {concept}.",
    )

    messages = template.format_messages(concept="generators")

    assert len(messages) == 2
    assert isinstance(messages[0], SystemMessage)
    assert messages[0].content == "You are a Python tutor."
    assert isinstance(messages[1], HumanMessage)
    assert messages[1].content == "Explain generators."


def test_create_chat_prompt_with_history():
    template = create_chat_prompt_with_history(
        system_message="You are a Python tutor.",
        human_message="{question}",
    )

    history = [
        HumanMessage(content="What is Python?"),
        AIMessage(content="Python is a programming language."),
    ]

    messages = template.format_messages(
        chat_history=history,
        question="What are its features?",
    )

    assert len(messages) == 4
    assert isinstance(messages[0], SystemMessage)
    assert messages[1:] == [
        *history,
        HumanMessage(content="What are its features?"),
    ]
