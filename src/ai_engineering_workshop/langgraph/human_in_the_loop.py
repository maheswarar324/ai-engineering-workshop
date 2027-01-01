from typing import Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import interrupt


class OrderState(TypedDict):
    order_id: str
    validated: bool
    approved: bool
    status: str
    decision: str
    feedback: str


def validate_order(state: OrderState) -> dict[str, bool | str]:
    """Validate the order before requesting human approval."""
    return {
        "validated": True,
        "status": "awaiting_approval",
    }


def request_approval(state: OrderState) -> dict[str, bool | str]:
    """Pause execution until a human provides a structured decision."""

    human_response = interrupt(
        {
            "order_id": state["order_id"],
            "message": "Please review this order.",
            "options": ["approve", "reject", "request_changes"],
        }
    )

    decision = human_response["decision"]
    feedback = human_response.get("feedback", "")

    return {
        "approved": decision == "approve",
        "status": decision,
        "decision": decision,
        "feedback": feedback,
    }


def route_decision(
    state: OrderState,
) -> Literal[
    "complete_order",
    "reject_order",
    "request_order_changes",
]:
    """Route the workflow according to the human decision."""

    if state["decision"] == "approve":
        return "complete_order"

    if state["decision"] == "reject":
        return "reject_order"

    return "request_order_changes"


def complete_order(state: OrderState) -> dict[str, str]:
    """Mark the approved order as completed."""
    return {"status": "completed"}


def reject_order(state: OrderState) -> dict[str, str]:
    """Record that the order was rejected."""
    return {"status": "rejected"}


def request_order_changes(state: OrderState) -> dict[str, str]:
    """Record that changes have been requested for the order."""
    return {"status": "changes_requested"}


def build_human_in_the_loop_workflow() -> CompiledStateGraph:
    builder = StateGraph(OrderState)

    builder.add_node("validate_order", validate_order)
    builder.add_node("request_approval", request_approval)
    builder.add_node("complete_order", complete_order)
    builder.add_node("reject_order", reject_order)
    builder.add_node("request_order_changes", request_order_changes)

    builder.add_edge(START, "validate_order")
    builder.add_edge("validate_order", "request_approval")

    builder.add_conditional_edges(
        "request_approval",
        route_decision,
        {
            "complete_order": "complete_order",
            "reject_order": "reject_order",
            "request_order_changes": "request_order_changes",
        },
    )

    builder.add_edge("complete_order", END)
    builder.add_edge("reject_order", END)
    builder.add_edge("request_order_changes", END)

    return builder.compile(checkpointer=InMemorySaver())
