from ai_engineering_workshop.langgraph.nodes_and_edges import (
    build_workflow,
    format_response,
    generate_answer,
    process_question,
)


def test_process_question_strips_whitespace() -> None:
    state = {"question": "  What is LangGraph?  "}

    result = process_question(state)

    assert result == {"processed_question": "What is LangGraph?"}


def test_generate_answer_uses_processed_question() -> None:
    state = {
        "question": "What is LangGraph?",
        "processed_question": "What is LangGraph?",
    }

    result = generate_answer(state)

    assert result == {"answer": "Answering: What is LangGraph?"}


def test_format_response_uses_generated_answer() -> None:
    state = {
        "question": "What is LangGraph?",
        "processed_question": "What is LangGraph?",
        "answer": "Answering: What is LangGraph?",
    }

    result = format_response(state)

    assert result == {"response": ("Final response: Answering: What is LangGraph?")}


def test_workflow_executes_all_nodes_and_returns_final_state() -> None:
    graph = build_workflow()

    result = graph.invoke({"question": "  What is LangGraph?  "})

    assert result == {
        "question": "  What is LangGraph?  ",
        "processed_question": "What is LangGraph?",
        "answer": "Answering: What is LangGraph?",
        "response": ("Final response: Answering: What is LangGraph?"),
    }
