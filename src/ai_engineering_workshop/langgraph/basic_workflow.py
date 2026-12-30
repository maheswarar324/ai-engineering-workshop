from typing import NotRequired, TypedDict

from langgraph.graph import END, START, StateGraph


class WorkflowState(TypedDict):
    user_request: str
    identified_task: NotRequired[str]
    processed_result: NotRequired[str]
    final_response: NotRequired[str]


def identify_task(state: WorkflowState) -> dict:
    """Identify the type of user request."""
    return {"identified_task": "general_question"}


def process_request(state: WorkflowState) -> dict:
    """Process the identified user request."""
    return {"processed_result": (f"Processed: {state['user_request']}")}


def generate_response(state: WorkflowState) -> dict:
    """Generate the final response."""
    return {"final_response": state["processed_result"]}


def build_basic_workflow():
    """Build and compile the basic workflow graph."""
    builder = StateGraph(WorkflowState)

    builder.add_node("identify_task", identify_task)
    builder.add_node("process_request", process_request)
    builder.add_node("generate_response", generate_response)

    builder.add_edge(START, "identify_task")
    builder.add_edge("identify_task", "process_request")
    builder.add_edge("process_request", "generate_response")
    builder.add_edge("generate_response", END)

    return builder.compile()
