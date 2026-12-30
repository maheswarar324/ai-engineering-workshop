# uv run python .\examples\langgraph\send_demo.py
from ai_engineering_workshop.langgraph.send import (
    build_send_workflow,
)


def main() -> None:
    workflow = build_send_workflow()

    result = workflow.invoke(
        {
            "documents": [
                "Document A",
                "Document B",
                "Document C",
            ],
            "results": [],
        }
    )

    print("Final workflow state:")
    print(result)


if __name__ == "__main__":
    main()
