import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class SendState(TypedDict):
    documents: list[str]
    results: Annotated[list[str], operator.add]


class DocumentState(TypedDict):
    document: str


def process_document(state: DocumentState) -> dict[str, list[str]]:
    document = state["document"]

    return {
        "results": [f"Processed: {document}"],
    }


def dispatch_documents(state: SendState) -> list[Send]:
    return [
        Send(
            node="process_document",
            arg={"document": document},
        )
        for document in state["documents"]
    ]


def build_send_workflow():
    builder = StateGraph(SendState)

    builder.add_node("process_document", process_document)

    builder.add_conditional_edges(
        START,
        dispatch_documents,
    )

    builder.add_edge("process_document", END)

    return builder.compile()
