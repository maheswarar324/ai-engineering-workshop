# uv run python examples/lcel_workflow_demo.py

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser

from ai_engineering_workshop.integrations.langchain_chat_model import (
    create_chat_model,
)
from ai_engineering_workshop.prompts.prompt_templates import (
    create_chat_prompt_with_history,
)


def main():
    load_dotenv()

    # 1. Create the chat model
    model = create_chat_model()

    # 2. Define conversation history
    chat_history = [
        HumanMessage(content="What is Python?"),
        AIMessage(content="Python is a high-level programming language."),
    ]

    # 3. Create the prompt template
    prompt = create_chat_prompt_with_history(
        system_message="You are an experienced Python tutor.",
        human_message="Explain {concept} with a practical example.",
    )

    # 4. Create the output parser
    output_parser = StrOutputParser()

    # 5. Compose the LCEL workflow
    chain = prompt | model | output_parser

    # 6. Invoke the complete workflow
    result = chain.invoke(
        {
            "chat_history": chat_history,
            "concept": "Python decorators",
        }
    )

    print(f"Result type: {type(result)}")
    print(f"Is string: {isinstance(result, str)}")
    print(f"Result representation: {result!r}")
    print(f"String conversion type: {type(str(result))}")

    # 7. Display the result
    print("\n========== INTEGRATED LCEL WORKFLOW ==========")
    print(f"\nResult type: {type(result)}")
    print(f"\nGenerated response:\n{result}")


if __name__ == "__main__":
    main()
