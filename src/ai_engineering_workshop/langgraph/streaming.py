# uv run python -c "from ai_engineering_workshop.langgraph.streaming import build_streaming_workflow, get_initial_state; graph = build_streaming_workflow(); print(graph.invoke(get_initial_state()))"
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class StreamingState(TypedDict):
    question: str
    processed_question: str
    answer: str
    formatted_response: str


def process_question(state: StreamingState) -> dict[str, str]:
    return {"processed_question": state["question"].strip()}


def generate_answer(state: StreamingState) -> dict[str, str]:
    return {
        "answer": (
            "LangGraph is a framework for building stateful, orchestrated workflows."
        )
    }


def format_response(state: StreamingState) -> dict[str, str]:
    return {"formatted_response": f"Answer: {state['answer']}"}


def build_streaming_workflow():
    builder = StateGraph(StreamingState)

    builder.add_node("process_question", process_question)
    builder.add_node("generate_answer", generate_answer)
    builder.add_node("format_response", format_response)

    builder.add_edge(START, "process_question")
    builder.add_edge("process_question", "generate_answer")
    builder.add_edge("generate_answer", "format_response")
    builder.add_edge("format_response", END)

    return builder.compile()


def get_initial_state() -> StreamingState:
    return {
        "question": "What is LangGraph?",
        "processed_question": "",
        "answer": "",
        "formatted_response": "",
    }


# uv run python -c "from ai_engineering_workshop.langgraph.streaming import demonstrate_updates; demonstrate_updates()"
def demonstrate_updates():
    graph = build_streaming_workflow()

    for update in graph.stream(
        get_initial_state(),
        stream_mode="updates",
    ):
        print(update)


# uv run python -c "from ai_engineering_workshop.langgraph.streaming import demonstrate_values; demonstrate_values()"
def demonstrate_values():
    graph = build_streaming_workflow()

    for value in graph.stream(
        get_initial_state(),
        stream_mode="values",
    ):
        print(value)
