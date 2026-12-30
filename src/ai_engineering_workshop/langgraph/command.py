from typing import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class CommandState(TypedDict):
    question: str
    answer: str
    status: str


def generate_answer(
    state: CommandState,
) -> Command[CommandState]:
    return Command(
        update={
            "answer": "LangGraph supports command-based routing.",
            "status": "completed",
        },
        goto="format_response",
    )


def format_response(state: CommandState) -> dict[str, str]:
    return {
        "answer": f"Final response: {state['answer']}",
        "status": "formatted",
    }


def build_command_workflow():
    builder = StateGraph(CommandState)

    builder.add_node("generate_answer", generate_answer)
    builder.add_node("format_response", format_response)

    builder.add_edge(START, "generate_answer")
    builder.add_edge("format_response", END)
    # Notice that we deliberately omit the edge between generate_answer and format_response.

    return builder.compile()
