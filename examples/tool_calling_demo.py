# uv run python examples/tool_calling_demo.py


from langchain_core.messages import HumanMessage, ToolMessage

from ai_engineering_workshop.integrations.langchain_chat_model import create_chat_model
from ai_engineering_workshop.tools import (
    add_numbers,
    execute_tool_calls,
    multiply_numbers,
)


def main() -> None:
    tool_details_demo()
    demonstrate_gemini_tool_calling()
    demonstrate_gemini_multiple_tool_calling()


def tool_details_demo() -> None:
    print("========== TOOL INFORMATION ==========")

    print(f"Tool name: {add_numbers.name}")
    print(f"Description: {add_numbers.description}")

    print("\n========== TOOL SCHEMA ==========")

    schema = add_numbers.args_schema.model_json_schema()
    print(schema)

    print("\n========== DIRECT TOOL INVOCATION ==========")

    result = add_numbers.invoke(
        {
            "a": 25,
            "b": 35,
        }
    )

    print(f"Result: {result}")
    print(f"Result type: {type(result)}")


def demonstrate_gemini_tool_calling() -> None:
    print("\n========== GEMINI TOOL CALLING ==========")

    llm = create_chat_model()

    # Make the calculator tool available to Gemini.
    llm_with_tools = llm.bind_tools([add_numbers])

    # Ask Gemini a question that requires calculation.
    user_message = HumanMessage(content="What is 25 + 35? Use the calculator tool.")

    response = llm_with_tools.invoke([user_message])

    print("\n========== GEMINI RESPONSE ==========")
    print(f"Response type: {type(response)}")
    print(f"Content: {response.content}")

    print("\n========== TOOL CALLS ==========")
    print(response.tool_calls)

    # Check whether Gemini requested a tool.
    if not response.tool_calls:
        print("Gemini did not request any tools.")
        return

    # Execute the requested tool.
    tool_call = response.tool_calls[0]

    print("\n========== TOOL EXECUTION ==========")

    tool_result = add_numbers.invoke(tool_call["args"])

    print(f"Tool result: {tool_result}")

    # Send the tool result back to Gemini.
    tool_message = ToolMessage(
        content=str(tool_result),
        tool_call_id=tool_call["id"],
    )

    final_response = llm_with_tools.invoke(
        [
            user_message,
            response,
            tool_message,
        ]
    )

    print("\n========== FINAL LLM RESPONSE ==========")
    print(final_response.content)


def demonstrate_gemini_multiple_tool_calling() -> None:
    print("\n========== GEMINI MULTIPLE TOOL CALLING ==========")

    llm = create_chat_model()

    # Make both calculator tools available to Gemini.
    llm_with_tools = llm.bind_tools([add_numbers, multiply_numbers])

    user_message = HumanMessage(
        content=(
            "Calculate 25 + 35 using the addition tool, "
            "and calculate 12 * 8 using the multiplication tool. "
            "Use both tools."
        )
    )

    response = llm_with_tools.invoke([user_message])

    print("\n========== GEMINI RESPONSE ==========")
    print(f"Response type: {type(response)}")
    print(f"Content: {response.content}")

    print("\n========== TOOL CALLS ==========")
    print(response.tool_calls)

    if not response.tool_calls:
        print("Gemini did not request any tools.")
        return

    tools_by_name = {
        "add_numbers": add_numbers,
        "multiply_numbers": multiply_numbers,
    }

    # Execute all requested tools and collect their results.
    tool_messages = execute_tool_calls(
        response.tool_calls,
        tools_by_name,
    )

    # Send all tool results back to Gemini in one request.
    final_response = llm_with_tools.invoke(
        [
            user_message,
            response,
            *tool_messages,
        ]
    )

    print("\n========== FINAL RESPONSE ==========")
    print(final_response.content)


if __name__ == "__main__":
    main()
