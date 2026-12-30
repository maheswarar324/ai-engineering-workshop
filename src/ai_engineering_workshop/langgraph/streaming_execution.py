import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send


class StreamingExecutionState(TypedDict):
    documents: list[str]
    results: Annotated[list[str], operator.add]
    status: str


class DocumentTaskState(TypedDict):
    document: str


def prepare_documents(
    state: StreamingExecutionState,
) -> Command[StreamingExecutionState]:
    return Command(
        update={"status": "prepared"},
        goto="dispatch_documents",
    )


def begin_dispatch(
    state: StreamingExecutionState,
) -> dict[str, str]:
    return {"status": "processing"}


def process_document(
    state: DocumentTaskState,
) -> dict[str, list[str]]:
    document = state["document"]

    return {
        "results": [f"Processed: {document}"],
    }


def dispatch_documents(
    state: StreamingExecutionState,
) -> list[Send]:
    return [
        Send(
            node="process_document",
            arg={"document": document},
        )
        for document in state["documents"]
    ]


def build_streaming_execution_workflow():
    builder = StateGraph(StreamingExecutionState)

    builder.add_node("prepare_documents", prepare_documents)
    builder.add_node("dispatch_documents", begin_dispatch)
    builder.add_node("process_document", process_document)

    builder.add_edge(START, "prepare_documents")

    builder.add_conditional_edges(
        "dispatch_documents",
        dispatch_documents,
    )

    builder.add_edge("process_document", END)

    return builder.compile()
