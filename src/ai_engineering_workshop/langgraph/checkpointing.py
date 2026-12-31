from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph


class ConversationState(TypedDict):
    messages: list[str]
    message_count: int


def add_message(state: ConversationState) -> dict:
    return {"messages": [*state["messages"], "Hello from LangGraph"]}


def count_messages(state: ConversationState) -> dict:
    return {"message_count": len(state["messages"])}


def build_checkpointing_workflow(
    interrupt_before: list[str] | None = None,
) -> CompiledStateGraph:
    builder = StateGraph(ConversationState)

    builder.add_node("add_message", add_message)
    builder.add_node("count_messages", count_messages)

    builder.add_edge(START, "add_message")
    builder.add_edge("add_message", "count_messages")
    builder.add_edge("count_messages", END)

    checkpointer = InMemorySaver()

    return builder.compile(
        checkpointer=checkpointer,
        interrupt_before=interrupt_before,
    )
