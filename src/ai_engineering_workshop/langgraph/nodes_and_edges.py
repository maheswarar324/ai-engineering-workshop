from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class WorkflowState(TypedDict):
    question: str
    processed_question: str
    answer: str
    response: str


def process_question(state: WorkflowState) -> dict:
    return {"processed_question": state["question"].strip()}


def generate_answer(state: WorkflowState) -> dict:
    return {"answer": f"Answering: {state['processed_question']}"}


def format_response(state: WorkflowState) -> dict:
    return {"response": f"Final response: {state['answer']}"}


def build_workflow():
    builder = StateGraph(WorkflowState)

    builder.add_node("process_question", process_question)
    builder.add_node("generate_answer", generate_answer)
    builder.add_node("format_response", format_response)

    builder.add_edge(START, "process_question")
    builder.add_edge("process_question", "generate_answer")
    builder.add_edge("generate_answer", "format_response")
    builder.add_edge("format_response", END)

    return builder.compile()
