# uv run python examples/langgraph/conditional_edges_demo.py

from ai_engineering_workshop.langgraph.conditional_edges import (
    build_conditional_workflow,
)


def main() -> None:
    graph = build_conditional_workflow()

    valid_result = graph.invoke({"question": "What is LangGraph?"})

    print(valid_result)

    invalid_result = graph.invoke({"question": "Hi"})
    print(invalid_result)


if __name__ == "__main__":
    main()
