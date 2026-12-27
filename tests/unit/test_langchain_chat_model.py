from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage

from ai_engineering_workshop.integrations.langchain_chat_model import (
    generate_batch_responses,
    generate_response,
    stream_response,
)


def test_generate_response_calls_model_invoke():
    model = Mock()
    messages = [HumanMessage(content="Hello")]

    generate_response(model, messages)

    model.invoke.assert_called_once_with(messages)


def test_generate_response_returns_ai_message():
    expected_response = AIMessage(content="Hello there!")

    model = Mock()
    model.invoke.return_value = expected_response

    response = generate_response(model, [HumanMessage(content="Hello")])

    assert response is expected_response


def test_generate_response_propagates_exception():
    model = Mock()
    model.invoke.side_effect = RuntimeError("API unavailable")

    with pytest.raises(RuntimeError, match="API unavailable"):
        generate_response(model, [HumanMessage(content="Hello")])


def test_generate_batch_responses_calls_model_batch():
    model = Mock()

    batch_messages = [
        [HumanMessage(content="Question 1")],
        [HumanMessage(content="Question 2")],
    ]

    generate_batch_responses(model, batch_messages)

    model.batch.assert_called_once_with(batch_messages)


def test_generate_batch_responses_returns_responses():
    expected_responses = [
        AIMessage(content="Response 1"),
        AIMessage(content="Response 2"),
    ]

    model = Mock()
    model.batch.return_value = expected_responses

    batch_messages = [
        [HumanMessage(content="Question 1")],
        [HumanMessage(content="Question 2")],
    ]

    responses = generate_batch_responses(model, batch_messages)

    assert responses is expected_responses
    assert len(responses) == 2


def test_generate_batch_responses_propagates_exception():
    model = Mock()
    model.batch.side_effect = RuntimeError("API unavailable")

    batch_messages = [
        [HumanMessage(content="Question 1")],
        [HumanMessage(content="Question 2")],
    ]

    with pytest.raises(RuntimeError, match="API unavailable"):
        generate_batch_responses(model, batch_messages)


def test_stream_response_calls_model_stream():
    model = Mock()
    messages = [HumanMessage(content="Hello")]

    stream_response(model, messages)

    model.stream.assert_called_once_with(messages)


def test_stream_response_returns_chunks():
    expected_chunks = [
        AIMessageChunk(content="Hello "),
        AIMessageChunk(content="World!"),
    ]

    model = Mock()
    model.stream.return_value = iter(expected_chunks)

    messages = [HumanMessage(content="Hello")]

    chunks = list(stream_response(model, messages))

    assert chunks == expected_chunks
    assert len(chunks) == 2


def test_stream_response_propagates_iteration_exception():
    def failing_stream():
        yield AIMessageChunk(content="Hello")
        raise RuntimeError("Streaming failed")

    model = Mock()
    model.stream.return_value = failing_stream()

    messages = [HumanMessage(content="Hello")]

    with pytest.raises(RuntimeError, match="Streaming failed"):
        list(stream_response(model, messages))
