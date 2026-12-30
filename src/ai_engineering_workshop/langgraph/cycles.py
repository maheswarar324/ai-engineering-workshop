from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class CyclesState(TypedDict):
    """State for the iterative answer-improvement workflow."""

    question: str
    answer: str
    quality_score: int
    iteration: int
    max_iterations: int
    status: str


def generate_answer(state: CyclesState) -> dict:
    """Generate the initial answer."""
    return {
        "answer": f"Initial answer to: {state['question']}",
        "status": "generated",
    }


def evaluate_answer(state: CyclesState) -> dict:
    """Evaluate the current answer and update its quality score."""
    scores = [45, 65, 75, 85]

    iteration = state["iteration"] + 1
    score = scores[min(iteration - 1, len(scores) - 1)]

    return {
        "quality_score": score,
        "iteration": iteration,
        "status": "evaluated",
    }


def improve_answer(state: CyclesState) -> dict:
    """Improve the current answer."""
    return {
        "answer": (f"{state['answer']} Improved with additional detail and clarity."),
        "status": "improved",
    }


def route_after_evaluation(
    state: CyclesState,
) -> Literal["improve_answer", "end"]:
    """Determine whether to improve the answer or terminate."""
    if state["quality_score"] >= 80:
        return "end"

    if state["iteration"] >= state["max_iterations"]:
        return "end"

    return "improve_answer"


def build_cycles_workflow():
    """Build and compile the cyclic answer-improvement workflow."""
    workflow = StateGraph(CyclesState)

    workflow.add_node("generate_answer", generate_answer)
    workflow.add_node("evaluate_answer", evaluate_answer)
    workflow.add_node("improve_answer", improve_answer)

    workflow.add_edge(START, "generate_answer")
    workflow.add_edge("generate_answer", "evaluate_answer")

    workflow.add_conditional_edges(
        "evaluate_answer",
        route_after_evaluation,
        {
            "improve_answer": "improve_answer",
            "end": END,
        },
    )

    workflow.add_edge("improve_answer", "evaluate_answer")

    return workflow.compile()
