import pytest
from langchain_core.runnables import (
    RunnableConfig,
    RunnableGenerator,
    RunnableLambda,
    RunnableParallel,
    RunnableSequence,
)


def test_runnable_lambda_invoke():
    runnable = RunnableLambda(lambda value: value.upper())

    result = runnable.invoke("hello")

    assert result == "HELLO"


def test_runnable_lambda_batch():
    runnable = RunnableLambda(lambda value: value.upper())

    result = runnable.batch(["hello", "world"])

    assert result == ["HELLO", "WORLD"]


def test_runnable_lambda_stream():
    runnable = RunnableLambda(lambda value: value.upper())

    result = list(runnable.stream("hello"))

    assert result == ["HELLO"]


def test_runnable_pipe_operator_composes_runnables():
    strip_runnable = RunnableLambda(lambda value: value.strip())
    upper_runnable = RunnableLambda(lambda value: value.upper())

    chain = strip_runnable | upper_runnable

    result = chain.invoke("  hello world  ")

    assert result == "HELLO WORLD"


def test_runnable_composition_creates_runnable_sequence():
    first = RunnableLambda(lambda value: value.strip())
    second = RunnableLambda(lambda value: value.upper())

    chain = first | second

    assert isinstance(chain, RunnableSequence)


def test_runnable_composition_raises_error_for_incompatible_output():
    first = RunnableLambda(lambda value: {"message": value})
    second = RunnableLambda(lambda value: value.upper())

    chain = first | second

    with pytest.raises(AttributeError):
        chain.invoke("hello")


def test_runnable_sequence_invoke():
    first = RunnableLambda(lambda value: value + 1)
    second = RunnableLambda(lambda value: value * 2)

    chain = first | second

    assert chain.invoke(5) == 12


def test_runnable_sequence_batch():
    first = RunnableLambda(lambda value: value + 1)
    second = RunnableLambda(lambda value: value * 2)

    chain = first | second

    assert chain.batch([1, 2, 3]) == [4, 6, 8]


def test_runnable_lambda_stream_returns_single_chunk():
    runnable = RunnableLambda(lambda value: value.upper())

    chunks = list(runnable.stream("hello"))

    assert chunks == ["HELLO"]


def test_runnable_generator_stream_returns_incremental_chunks():
    def split_into_characters(input_stream):
        for text in input_stream:
            yield from text

    runnable = RunnableGenerator(split_into_characters)

    chunks = list(runnable.stream("hello"))

    assert chunks == ["h", "e", "l", "l", "o"]


def test_runnable_lambda_receives_configuration():
    def inspect_config(value: str, config: RunnableConfig):
        return {
            "input": value,
            "tags": config.get("tags", []),
            "metadata": config.get("metadata", {}),
        }

    runnable = RunnableLambda(inspect_config)

    result = runnable.invoke(
        "hello",
        config={
            "run_name": "configuration_test",
            "tags": ["workshop", "testing"],
            "metadata": {"environment": "development"},
        },
    )

    assert result == {
        "input": "hello",
        "tags": ["workshop", "testing"],
        "metadata": {"environment": "development"},
    }


def test_runnable_sequence_propagates_metadata():
    observed_workflows = []

    def add_one(value, config: RunnableConfig):
        observed_workflows.append(config.get("metadata", {}).get("workflow"))
        return value + 1

    def double(value, config: RunnableConfig):
        observed_workflows.append(config.get("metadata", {}).get("workflow"))
        return value * 2

    chain = RunnableLambda(add_one) | RunnableLambda(double)

    result = chain.invoke(
        5,
        config={"metadata": {"workflow": "lesson-6"}},
    )

    assert result == 12
    assert observed_workflows == ["lesson-6", "lesson-6"]


def test_runnable_batch_accepts_max_concurrency():
    runnable = RunnableLambda(lambda value: value * 2)

    result = runnable.batch(
        [1, 2, 3, 4],
        config={"max_concurrency": 2},
    )

    assert result == [2, 4, 6, 8]


def test_runnable_batch_accepts_tags_and_metadata():
    runnable = RunnableLambda(
        lambda value, config: (
            value,
            config.get("tags", []),
            config.get("metadata", {}),
        )
    )

    result = runnable.batch(
        ["hello", "world"],
        config={
            "tags": ["batch-test"],
            "metadata": {"environment": "test"},
        },
    )

    assert result == [
        ("hello", ["batch-test"], {"environment": "test"}),
        ("world", ["batch-test"], {"environment": "test"}),
    ]


def test_runnable_parallel_executes_multiple_operations():
    parallel = RunnableParallel(
        total=RunnableLambda(sum),
        maximum=RunnableLambda(max),
        minimum=RunnableLambda(min),
    )

    result = parallel.invoke([100, 200, 300, 400])

    assert result == {
        "total": 1000,
        "maximum": 400,
        "minimum": 100,
    }


def test_runnable_parallel_passes_same_input_to_each_branch():
    parallel = RunnableParallel(
        doubled=RunnableLambda(lambda value: value * 2),
        squared=RunnableLambda(lambda value: value**2),
        incremented=RunnableLambda(lambda value: value + 1),
    )

    result = parallel.invoke(5)

    assert result == {
        "doubled": 10,
        "squared": 25,
        "incremented": 6,
    }


def test_runnable_parallel_composes_with_runnable_sequence():
    parallel = RunnableParallel(
        total=RunnableLambda(sum),
        maximum=RunnableLambda(max),
    )

    formatter = RunnableLambda(
        lambda result: f"Total: {result['total']}, Maximum: {result['maximum']}"
    )

    chain = parallel | formatter

    result = chain.invoke([100, 200, 300])

    assert result == "Total: 600, Maximum: 300"
