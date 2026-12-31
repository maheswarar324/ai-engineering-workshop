# uv run python .\examples\langgraph\checkpointing_demo.py

from ai_engineering_workshop.langgraph.checkpointing import (
    build_checkpointing_workflow,
)


def main() -> None:
    graph = build_checkpointing_workflow()

    conversation_1_config = {"configurable": {"thread_id": "conversation-1"}}

    demonstrate_thread_checkpointing(graph, conversation_1_config)
    demonstrate_separate_conversation(graph)
    demonstrate_interruption_and_resumption()

    get_checkpoint_state_history(graph, conversation_1_config)


def demonstrate_thread_checkpointing(graph, config) -> None:
    print("First invocation:")
    result = graph.invoke(
        {
            "messages": [],
            "message_count": 0,
        },
        config=config,
    )
    print(result)

    print("\nSecond invocation:")
    result = graph.invoke(
        {
            "messages": ["Second input"],
        },
        config=config,
    )
    print(result)

    print("\nConversation 1 state snapshot:")
    snapshot = graph.get_state(config)
    print(snapshot.values)


def demonstrate_separate_conversation(graph) -> None:
    config = {"configurable": {"thread_id": "conversation-2"}}

    print("\nSeparate conversation:")
    result = graph.invoke(
        {
            "messages": ["A new conversation"],
            "message_count": 0,
        },
        config=config,
    )
    print(result)


def demonstrate_interruption_and_resumption() -> None:
    config = {"configurable": {"thread_id": "interrupted-conversation"}}

    graph = build_checkpointing_workflow(interrupt_before=["count_messages"])

    print("\nInterrupted workflow:")
    result = graph.invoke(
        {
            "messages": [],
            "message_count": 0,
        },
        config=config,
    )
    print("Interrupted result:", result)

    snapshot = graph.get_state(config)
    print("Pending nodes:", snapshot.next)

    print("\nResuming workflow:")
    result = graph.invoke(None, config=config)
    print("Completed result:", result)

    completed_snapshot = graph.get_state(config)
    print("Pending nodes after completion:", completed_snapshot.next)


def get_checkpoint_state_history(graph, config) -> None:
    print("\nCheckpoint history:")

    for index, snapshot in enumerate(
        graph.get_state_history(config),
        start=1,
    ):
        print(f"\nCheckpoint {index}")
        print("Created at:", snapshot.created_at)
        print("Values:", snapshot.values)
        print("Metadata:", snapshot.metadata)
        print("Next nodes:", snapshot.next)


if __name__ == "__main__":
    main()
