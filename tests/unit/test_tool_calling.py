from ai_engineering_workshop.tools import (
    add_numbers,
    execute_tool_calls,
    multiply_numbers,
)


def test_tool_details() -> None:
    assert add_numbers.name == "add_numbers"
    assert add_numbers.description == "Add two numbers and return their sum."


def test_tool_execution() -> None:
    result = add_numbers.invoke({"a": 10, "b": 20})

    assert result == 30


def test_multiply_numbers() -> None:
    result = multiply_numbers.invoke({"a": 12, "b": 8})

    assert result == 96


def test_tool_input_schema() -> None:
    schema = add_numbers.args_schema.model_json_schema()

    assert schema["properties"]["a"]["type"] == "integer"
    assert schema["properties"]["b"]["type"] == "integer"
    assert schema["required"] == ["a", "b"]


def test_multiple_tool_execution() -> None:
    tool_calls = [
        {
            "name": "add_numbers",
            "args": {"a": 25, "b": 35},
            "id": "call_add",
        },
        {
            "name": "multiply_numbers",
            "args": {"a": 12, "b": 8},
            "id": "call_multiply",
        },
    ]

    tools_by_name = {
        "add_numbers": add_numbers,
        "multiply_numbers": multiply_numbers,
    }

    tool_messages = execute_tool_calls(tool_calls, tools_by_name)

    assert len(tool_messages) == 2


def test_tool_call_id_matching() -> None:
    tool_calls = [
        {
            "name": "add_numbers",
            "args": {"a": 25, "b": 35},
            "id": "call_add",
        },
        {
            "name": "multiply_numbers",
            "args": {"a": 12, "b": 8},
            "id": "call_multiply",
        },
    ]

    tools_by_name = {
        "add_numbers": add_numbers,
        "multiply_numbers": multiply_numbers,
    }

    tool_messages = execute_tool_calls(tool_calls, tools_by_name)

    assert tool_messages[0].content == "60"
    assert tool_messages[0].tool_call_id == "call_add"

    assert tool_messages[1].content == "96"
    assert tool_messages[1].tool_call_id == "call_multiply"
