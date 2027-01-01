# uv run python examples/langgraph/human_in_the_loop_demo.py

from langgraph.types import Command

from ai_engineering_workshop.langgraph.human_in_the_loop import (
    build_human_in_the_loop_workflow,
)


def main() -> None:
    demonstrate_basic_approval()


def demonstrate_basic_approval() -> None:
    """Demonstrate workflow interruption and human approval."""
    workflow = build_human_in_the_loop_workflow()

    config = {
        "configurable": {
            "thread_id": "order-001",
        }
    }

    initial_state = {
        "order_id": "ORD-001",
        "validated": False,
        "approved": False,
        "status": "pending",
        "decision": "",
        "feedback": "",
    }

    result = workflow.invoke(initial_state, config=config)

    print("\n--- Workflow interrupted ---")
    print(result)

    result = workflow.invoke(
        Command(
            resume={
                "decision": "approve",
                "feedback": "Order details look correct.",
            }
        ),
        config=config,
    )

    print("\n--- Workflow resumed and completed ---")
    print(result)


if __name__ == "__main__":
    main()
