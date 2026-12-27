from dotenv import load_dotenv
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)

from ai_engineering_workshop.integrations.langchain_chat_model import (
    create_chat_model,
    generate_response,
)


def main():
    load_dotenv()

    model = create_chat_model()

    demonstrate_chat_model(model)


def demonstrate_chat_model(model) -> None:

    # --------------------------------------------------
    # 1. Invoke: Single conversation
    # --------------------------------------------------

    print("\n========== INVOKE ==========")

    messages = [
        SystemMessage(content="You are a helpful Python tutor."),
        HumanMessage(content="Explain Python decorators in simple terms."),
    ]

    response = generate_response(model, messages)

    inspect_response(response)

    # --------------------------------------------------
    # 2. Batch: Multiple independent conversations
    # --------------------------------------------------

    print("\n========== BATCH ==========")

    batch_messages = [
        [
            SystemMessage(content="You are a helpful Python tutor."),
            HumanMessage(content="Explain Python decorators."),
        ],
        [
            SystemMessage(content="You are a helpful Python tutor."),
            HumanMessage(content="Explain Python generators."),
        ],
        [
            SystemMessage(content="You are a helpful Python tutor."),
            HumanMessage(content="Explain Python context managers."),
        ],
    ]

    batch_responses = model.batch(batch_messages)

    for index, batch_response in enumerate(batch_responses, start=1):
        print(f"\n--- Batch Response {index} ---")
        print(extract_text(batch_response.content))

    # --------------------------------------------------
    # 3. Stream: Progressive response generation
    # --------------------------------------------------

    print("\n========== STREAM ==========")

    stream_messages = [
        SystemMessage(content="You are a helpful Python tutor."),
        HumanMessage(
            content="Explain how Python decorators work, with a simple example."
        ),
    ]

    print("\nStreaming response:\n")

    for chunk in model.stream(stream_messages):
        print(extract_text(chunk.content), end="", flush=True)

    print("\n\nStreaming completed.")


def extract_text(content):
    """Extract readable text from LangChain message content."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return str(content)


def inspect_response(response):
    """Display the LangChain AIMessage response details."""

    print("\n--- Response inspection ---")

    print(f"Response type: {type(response)}")

    print(f"\nContent type: {type(response.content)}")

    print(f"\nGenerated text:\n{extract_text(response.content)}")

    print(f"\nUsage metadata:\n{response.usage_metadata}")

    print(f"\nResponse metadata:\n{response.response_metadata}")


if __name__ == "__main__":
    main()
