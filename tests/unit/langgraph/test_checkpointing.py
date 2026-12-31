# uv run pytest tests/unit/langgraph/test_checkpointing.py -v

from ai_engineering_workshop.langgraph.checkpointing import (
    build_checkpointing_workflow,
)


def test_checkpointing_workflow_adds_message():
    workflow = build_checkpointing_workflow()

    config = {"configurable": {"thread_id": "conversation-1"}}

    result = workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    assert result["messages"] == ["Hello from LangGraph"]
    assert result["message_count"] == 1


def test_same_thread_id_retains_conversation_state():
    workflow = build_checkpointing_workflow()

    config = {"configurable": {"thread_id": "conversation-1"}}

    first_result = workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    second_result = workflow.invoke(
        {"message_count": 0},
        config=config,
    )

    assert first_result["messages"] == ["Hello from LangGraph"]

    assert second_result["messages"] == [
        "Hello from LangGraph",
        "Hello from LangGraph",
    ]

    assert second_result["message_count"] == 2


def test_different_thread_ids_have_independent_conversations():
    workflow = build_checkpointing_workflow()

    first_config = {"configurable": {"thread_id": "conversation-1"}}
    second_config = {"configurable": {"thread_id": "conversation-2"}}

    initial_state = {"messages": [], "message_count": 0}

    first_result = workflow.invoke(initial_state, config=first_config)
    second_result = workflow.invoke(initial_state, config=second_config)

    assert first_result["messages"] == ["Hello from LangGraph"]
    assert second_result["messages"] == ["Hello from LangGraph"]

    assert first_result["message_count"] == 1
    assert second_result["message_count"] == 1


def test_get_state_returns_latest_checkpoint():
    workflow = build_checkpointing_workflow()

    config = {"configurable": {"thread_id": "conversation-1"}}

    workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    workflow.invoke(
        {"message_count": 0},
        config=config,
    )

    snapshot = workflow.get_state(config)

    assert snapshot.values["messages"] == [
        "Hello from LangGraph",
        "Hello from LangGraph",
    ]

    assert snapshot.values["message_count"] == 2


def test_state_update_without_reducer_replaces_existing_value():
    workflow = build_checkpointing_workflow()

    config = {"configurable": {"thread_id": "conversation-1"}}

    workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    updated_config = workflow.update_state(
        config,
        {
            "messages": [
                "Replacement message 1",
                "Replacement message 2",
            ]
        },
    )

    snapshot = workflow.get_state(updated_config)

    assert updated_config["configurable"]["thread_id"] == "conversation-1"

    assert snapshot.values["messages"] == [
        "Replacement message 1",
        "Replacement message 2",
    ]

    # Updating messages does not automatically recalculate message_count.
    assert snapshot.values["message_count"] == 1


def test_get_state_history_returns_historical_snapshots():
    workflow = build_checkpointing_workflow()

    config = {"configurable": {"thread_id": "conversation-1"}}

    workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    workflow.invoke(
        {"messages": ["Second input"]},
        config=config,
    )

    history = list(workflow.get_state_history(config))

    assert len(history) > 1

    # History is returned newest first.
    latest_snapshot = history[0]
    assert latest_snapshot.values == workflow.get_state(config).values

    # The latest snapshot represents completed execution.
    assert latest_snapshot.next == ()


def test_state_history_contains_intermediate_execution_snapshots():
    workflow = build_checkpointing_workflow()

    config = {"configurable": {"thread_id": "conversation-1"}}

    workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    history = list(workflow.get_state_history(config))

    pending_nodes = [node for snapshot in history for node in snapshot.next]

    assert "add_message" in pending_nodes
    assert "count_messages" in pending_nodes


def test_state_history_is_isolated_by_thread_id():
    workflow = build_checkpointing_workflow()

    conversation_1_config = {"configurable": {"thread_id": "conversation-1"}}
    conversation_2_config = {"configurable": {"thread_id": "conversation-2"}}

    workflow.invoke(
        {"messages": ["Conversation 1"], "message_count": 0},
        config=conversation_1_config,
    )

    workflow.invoke(
        {"messages": ["Conversation 2"], "message_count": 0},
        config=conversation_2_config,
    )

    history_1 = list(workflow.get_state_history(conversation_1_config))
    history_2 = list(workflow.get_state_history(conversation_2_config))

    assert history_1[0].values["messages"] == [
        "Conversation 1",
        "Hello from LangGraph",
    ]

    assert history_2[0].values["messages"] == [
        "Conversation 2",
        "Hello from LangGraph",
    ]


def test_interrupted_workflow_can_resume_from_checkpoint():
    workflow = build_checkpointing_workflow(interrupt_before=["count_messages"])

    config = {"configurable": {"thread_id": "conversation-1"}}

    interrupted_result = workflow.invoke(
        {"messages": [], "message_count": 0},
        config=config,
    )

    assert interrupted_result["messages"] == ["Hello from LangGraph"]
    assert interrupted_result["message_count"] == 0

    snapshot = workflow.get_state(config)

    assert snapshot.next == ("count_messages",)

    completed_result = workflow.invoke(None, config=config)

    assert completed_result["messages"] == ["Hello from LangGraph"]
    assert completed_result["message_count"] == 1

    completed_snapshot = workflow.get_state(config)

    assert completed_snapshot.next == ()
