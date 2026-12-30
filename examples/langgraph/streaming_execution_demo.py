# uv run python .\examples\langgraph\streaming_execution_demo.py

from ai_engineering_workshop.langgraph.streaming_execution import (
    build_streaming_execution_workflow,
)


def main() -> None:
    workflow = build_streaming_execution_workflow()

    initial_state = {
        "documents": [
            "Document A",
            "Document B",
            "Document C",
        ],
        "results": [],
        "status": "pending",
    }

    print("Workflow execution updates:")

    for update in workflow.stream(
        initial_state,
        stream_mode="updates",
    ):
        print(update)

    print("\nFinal workflow state:")

    result = workflow.invoke(initial_state)
    print(result)


if __name__ == "__main__":
    main()
