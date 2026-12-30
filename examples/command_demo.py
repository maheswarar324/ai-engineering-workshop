# uv run python examples\command_demo.py

from ai_engineering_workshop.langgraph.command import (
    build_command_workflow,
)


def main() -> None:
    workflow = build_command_workflow()

    result = workflow.invoke(
        {
            "question": "What is Command in LangGraph?",
            "answer": "",
            "status": "pending",
        }
    )

    print("Final workflow state:")
    print(result)


if __name__ == "__main__":
    main()
