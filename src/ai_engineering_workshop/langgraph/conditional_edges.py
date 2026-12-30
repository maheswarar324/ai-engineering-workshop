from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class ConditionalWorkflowState(TypedDict):
    question: str
    processed_question: str
    response: str


def process_question(state: ConditionalWorkflowState) -> dict:
    return {"processed_question": state["question"].strip()}


def route_question(
    state: ConditionalWorkflowState,
) -> Literal["valid", "invalid"]:
    if len(state["processed_question"]) >= 10:
        return "valid"

    return "invalid"


def generate_answer(state: ConditionalWorkflowState) -> dict:
    return {"response": f"Answering: {state['processed_question']}"}


def handle_invalid(state: ConditionalWorkflowState) -> dict:
    return {"response": "Invalid question. Please provide more details."}


def build_conditional_workflow():
    builder = StateGraph(ConditionalWorkflowState)

    builder.add_node("process_question", process_question)
    builder.add_node("generate_answer", generate_answer)
    builder.add_node("handle_invalid", handle_invalid)

    builder.add_edge(START, "process_question")

    builder.add_conditional_edges(
        "process_question",
        route_question,
        {
            "valid": "generate_answer",
            "invalid": "handle_invalid",
        },
    )

    builder.add_edge("generate_answer", END)
    builder.add_edge("handle_invalid", END)

    return builder.compile()
