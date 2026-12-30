from ai_engineering_workshop.langgraph.cycles import (
    build_cycles_workflow,
    route_after_evaluation,
)


def test_cycles_workflow_terminates_when_quality_threshold_is_met():
    """Workflow should terminate when the quality score reaches 80."""
    workflow = build_cycles_workflow()

    initial_state = {
        "question": "What is LangGraph?",
        "answer": "",
        "quality_score": 0,
        "iteration": 0,
        "max_iterations": 5,
        "status": "pending",
    }

    result = workflow.invoke(initial_state)

    assert result["quality_score"] >= 80
    assert result["iteration"] == 4
    assert result["status"] == "evaluated"
    assert "Improved with additional detail" in result["answer"]


def test_cycles_workflow_terminates_at_maximum_iterations():
    """Workflow should stop when the maximum iteration limit is reached."""
    workflow = build_cycles_workflow()

    initial_state = {
        "question": "What is LangGraph?",
        "answer": "",
        "quality_score": 0,
        "iteration": 0,
        "max_iterations": 2,
        "status": "pending",
    }

    result = workflow.invoke(initial_state)

    assert result["iteration"] == 2
    assert result["quality_score"] == 65
    assert result["status"] == "evaluated"


def test_route_after_evaluation():
    """Routing should select the correct destination."""
    assert (
        route_after_evaluation(
            {
                "question": "Test",
                "answer": "Test answer",
                "quality_score": 85,
                "iteration": 4,
                "max_iterations": 5,
                "status": "evaluated",
            }
        )
        == "end"
    )

    assert (
        route_after_evaluation(
            {
                "question": "Test",
                "answer": "Test answer",
                "quality_score": 65,
                "iteration": 2,
                "max_iterations": 5,
                "status": "evaluated",
            }
        )
        == "improve_answer"
    )
