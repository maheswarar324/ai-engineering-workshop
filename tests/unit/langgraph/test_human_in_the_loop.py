# uv run pytest tests/unit/langgraph/test_human_in_the_loop.py -v

import pytest
from langgraph.types import Command

from ai_engineering_workshop.langgraph.human_in_the_loop import (
    build_human_in_the_loop_workflow,
)


def test_workflow_interrupts_and_requests_human_approval() -> None:
    workflow = build_human_in_the_loop_workflow()

    config = {"configurable": {"thread_id": "order-001"}}

    initial_state = {
        "order_id": "ORD-001",
        "validated": False,
        "approved": False,
        "status": "pending",
        "decision": "",
        "feedback": "",
    }

    result = workflow.invoke(initial_state, config=config)

    assert result["validated"] is True
    assert result["approved"] is False
    assert result["status"] == "awaiting_approval"

    assert len(result["__interrupt__"]) == 1
    assert result["__interrupt__"][0].value == {
        "order_id": "ORD-001",
        "message": "Please review this order.",
        "options": ["approve", "reject", "request_changes"],
    }


@pytest.mark.parametrize(
    ("human_response", "expected_approved", "expected_status"),
    [
        (
            {
                "decision": "approve",
                "feedback": "Order details look correct.",
            },
            True,
            "completed",
        ),
        (
            {
                "decision": "reject",
                "feedback": "Order does not meet requirements.",
            },
            False,
            "rejected",
        ),
        (
            {
                "decision": "request_changes",
                "feedback": "Please correct the order quantity.",
            },
            False,
            "changes_requested",
        ),
    ],
)
def test_workflow_resumes_and_routes_human_decision(
    human_response: dict[str, str],
    expected_approved: bool,
    expected_status: str,
) -> None:
    workflow = build_human_in_the_loop_workflow()

    config = {"configurable": {"thread_id": "order-001"}}

    initial_state = {
        "order_id": "ORD-001",
        "validated": False,
        "approved": False,
        "status": "pending",
        "decision": "",
        "feedback": "",
    }

    # Execute until the human approval interrupt.
    workflow.invoke(initial_state, config=config)

    # Resume with structured human feedback.
    result = workflow.invoke(
        Command(resume=human_response),
        config=config,
    )

    assert result["validated"] is True
    assert result["approved"] is expected_approved
    assert result["status"] == expected_status
    assert result["decision"] == human_response["decision"]
    assert result["feedback"] == human_response["feedback"]
