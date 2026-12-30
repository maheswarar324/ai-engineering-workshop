from ai_engineering_workshop.langgraph.streaming_execution import (
    build_streaming_execution_workflow,
)


def test_streaming_execution_workflow_completes_successfully() -> None:
    workflow = build_streaming_execution_workflow()

    result = workflow.invoke(
        {
            "documents": ["Document A", "Document B", "Document C"],
            "results": [],
            "status": "pending",
        }
    )

    assert result["status"] == "processing"
    assert len(result["results"]) == 3


def test_streaming_execution_workflow_processes_all_documents() -> None:
    workflow = build_streaming_execution_workflow()

    result = workflow.invoke(
        {
            "documents": ["Document A", "Document B", "Document C"],
            "results": [],
            "status": "pending",
        }
    )

    assert sorted(result["results"]) == sorted(
        [
            "Processed: Document A",
            "Processed: Document B",
            "Processed: Document C",
        ]
    )


def test_streaming_execution_workflow_aggregates_worker_results() -> None:
    workflow = build_streaming_execution_workflow()

    result = workflow.invoke(
        {
            "documents": ["Document A", "Document A"],
            "results": [],
            "status": "pending",
        }
    )

    assert result["results"] == [
        "Processed: Document A",
        "Processed: Document A",
    ]


def test_streaming_execution_workflow_emits_updates() -> None:
    workflow = build_streaming_execution_workflow()

    updates = list(
        workflow.stream(
            {
                "documents": ["Document A", "Document B", "Document C"],
                "results": [],
                "status": "pending",
            },
            stream_mode="updates",
        )
    )

    node_names = [next(iter(update)) for update in updates]

    assert "prepare_documents" in node_names
    assert "dispatch_documents" in node_names
    assert node_names.count("process_document") == 3

    prepare_update = next(
        update["prepare_documents"]
        for update in updates
        if "prepare_documents" in update
    )
    dispatch_update = next(
        update["dispatch_documents"]
        for update in updates
        if "dispatch_documents" in update
    )

    assert prepare_update["status"] == "prepared"
    assert dispatch_update["status"] == "processing"
