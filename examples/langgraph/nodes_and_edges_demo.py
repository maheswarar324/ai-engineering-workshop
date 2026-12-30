# uv run python examples/langgraph/nodes_and_edges_demo.py

from ai_engineering_workshop.langgraph.nodes_and_edges import build_workflow


def main() -> None:
    graph = build_workflow()

    result = graph.invoke({"question": "  What is LangGraph?  "})

    print(result)


if __name__ == "__main__":
    main()
