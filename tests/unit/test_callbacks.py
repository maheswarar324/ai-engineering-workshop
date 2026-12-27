from unittest.mock import patch
from uuid import uuid4

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult

from ai_engineering_workshop.observability import (
    ExecutionTrackingCallback,
)


def test_callback_inherits_from_base_callback_handler():
    callback = ExecutionTrackingCallback()

    assert isinstance(callback, BaseCallbackHandler)


def test_chat_model_start_records_start_time():
    callback = ExecutionTrackingCallback()
    run_id = uuid4()

    with patch(
        "ai_engineering_workshop.observability.callbacks.perf_counter",
        return_value=10.0,
    ):
        callback.on_chat_model_start(
            serialized={},
            messages=[],
            run_id=run_id,
        )

    assert callback._start_times[run_id] == 10.0
    assert callback.records == []


def test_successful_execution_records_duration():
    callback = ExecutionTrackingCallback()
    run_id = uuid4()

    with patch(
        "ai_engineering_workshop.observability.callbacks.perf_counter",
        side_effect=[10.0, 12.5],
    ):
        callback.on_chat_model_start({}, [], run_id=run_id)
        callback.on_llm_end(LLMResult(generations=[]), run_id=run_id)

    assert len(callback.records) == 1

    record = callback.records[0]
    assert record.run_id == run_id
    assert record.status == "success"
    assert record.duration_seconds == 2.5
    assert record.error is None
    assert run_id not in callback._start_times


def test_failed_execution_records_error():
    callback = ExecutionTrackingCallback()
    run_id = uuid4()
    error = RuntimeError("Model execution failed")

    with patch(
        "ai_engineering_workshop.observability.callbacks.perf_counter",
        side_effect=[10.0, 11.5],
    ):
        callback.on_chat_model_start({}, [], run_id=run_id)
        callback.on_llm_error(error, run_id=run_id)

    assert len(callback.records) == 1

    record = callback.records[0]
    assert record.run_id == run_id
    assert record.status == "error"
    assert record.duration_seconds == 1.5
    assert record.error == "Model execution failed"
    assert run_id not in callback._start_times


def test_multiple_executions_are_tracked_independently():
    callback = ExecutionTrackingCallback()
    first_run_id = uuid4()
    second_run_id = uuid4()

    with patch(
        "ai_engineering_workshop.observability.callbacks.perf_counter",
        side_effect=[10.0, 11.0, 12.0, 14.0],
    ):
        callback.on_chat_model_start({}, [], run_id=first_run_id)
        callback.on_chat_model_start({}, [], run_id=second_run_id)

        callback.on_llm_end(
            LLMResult(generations=[]),
            run_id=first_run_id,
        )
        callback.on_llm_end(
            LLMResult(generations=[]),
            run_id=second_run_id,
        )

    assert len(callback.records) == 2
    assert callback.records[0].run_id == first_run_id
    assert callback.records[0].duration_seconds == 2.0
    assert callback.records[1].run_id == second_run_id
    assert callback.records[1].duration_seconds == 3.0
    assert callback._start_times == {}


def test_unknown_run_id_does_not_create_record():
    callback = ExecutionTrackingCallback()
    run_id = uuid4()

    callback.on_llm_end(
        LLMResult(generations=[]),
        run_id=run_id,
    )

    callback.on_llm_error(
        RuntimeError("Unknown execution"),
        run_id=run_id,
    )

    assert callback.records == []
    assert callback._start_times == {}


def test_callback_integrates_with_langchain_chat_model():
    from langchain_core.language_models.fake_chat_models import (
        FakeListChatModel,
    )

    callback = ExecutionTrackingCallback()

    model = FakeListChatModel(responses=["Hello from the mock model!"])

    response = model.invoke(
        "Hello",
        config={"callbacks": [callback]},
    )

    assert response.content == "Hello from the mock model!"

    assert len(callback.records) == 1

    record = callback.records[0]

    assert record.status == "success"
    assert record.duration_seconds >= 0
    assert record.error is None
    assert record.run_id is not None
