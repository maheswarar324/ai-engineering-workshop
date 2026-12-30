from ai_engineering_workshop.langgraph import state_management


def test_state_management_workflow_executes_all_nodes_and_returns_final_state():
    graph = state_management.build_state_workflow()

    result = graph.invoke({"question": "What is LangGraph?", "answer": ""})

    assert result["question"] == "What is LangGraph?"
    assert result["answer"] == "Answering: What is LangGraph?"
