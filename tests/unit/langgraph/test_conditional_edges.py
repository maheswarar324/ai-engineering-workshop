import pytest

from ai_engineering_workshop.langgraph.conditional_edges import (
    build_conditional_workflow,
    process_question,
    route_question,
)


def test_process_question_strips_whitespace() -> None:
    state = {"question": "  What is LangGraph?  "}

    result = process_question(state)

    assert result == {"processed_question": "What is LangGraph?"}


def test_route_question_returns_valid_for_long_question() -> None:
    state = {"processed_question": "What is LangGraph?"}

    result = route_question(state)

    assert result == "valid"


def test_route_question_returns_invalid_for_short_question() -> None:
    state = {"processed_question": "Hi"}

    result = route_question(state)

    assert result == "invalid"


@pytest.mark.parametrize(
    ("question", "expected_response"),
    [
        (
            "What is LangGraph?",
            "Answering: What is LangGraph?",
        ),
        (
            "Hi",
            "Invalid question. Please provide more details.",
        ),
    ],
)
def test_conditional_workflow_routes_correctly(
    question: str,
    expected_response: str,
) -> None:
    graph = build_conditional_workflow()

    result = graph.invoke({"question": question})

    assert result["response"] == expected_response
