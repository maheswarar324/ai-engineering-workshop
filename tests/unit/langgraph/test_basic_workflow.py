from ai_engineering_workshop.langgraph.basic_workflow import (
    build_basic_workflow,
)


def test_basic_workflow_executes_all_nodes_and_returns_final_state():
    graph = build_basic_workflow()

    result = graph.invoke({"user_request": "Explain regional sales"})

    assert result["user_request"] == "Explain regional sales"
    assert result["identified_task"] == "general_question"
    assert result["processed_result"] == ("Processed: Explain regional sales")
    assert result["final_response"] == ("Processed: Explain regional sales")
