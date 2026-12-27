from typing import Any

from langchain_core.messages import ToolMessage
from langchain_core.tools import tool


@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers and return their sum."""
    return a + b


@tool
def multiply_numbers(a: int, b: int) -> int:
    """Multiply two numbers and return their product."""
    return a * b


def execute_tool_calls(
    tool_calls: list[dict[str, Any]],
    tools_by_name: dict[str, Any],
) -> list[ToolMessage]:
    """Execute requested tools and return their results as messages."""

    tool_messages = []

    for tool_call in tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]

        selected_tool = tools_by_name[tool_name]
        result = selected_tool.invoke(tool_args)

        tool_messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"],
            )
        )

    return tool_messages
