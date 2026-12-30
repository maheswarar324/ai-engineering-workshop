from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class GraphState(TypedDict):
    """Define the shared state structure used by the graph."""

    question: str
    answer: str


def generate_answer(state: GraphState) -> dict:
    """Generate an answer using the question available in the state."""
    return {"answer": f"Answering: {state['question']}"}


def build_state_workflow():
    """Build and compile a simple question-answering workflow."""
    # Define the graph using GraphState as its state schema.
    builder = StateGraph(GraphState)

    # Register the node responsible for generating the answer.
    builder.add_node("generate_answer", generate_answer)

    # Define the execution flow from START through the node to END.
    builder.add_edge(START, "generate_answer")
    builder.add_edge("generate_answer", END)

    # Compile the graph so it can be invoked.
    return builder.compile()
