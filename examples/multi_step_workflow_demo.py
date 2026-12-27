# uv run python examples/multi_step_workflow_demo.py

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from ai_engineering_workshop.integrations.langchain_chat_model import (
    create_chat_model,
)
from ai_engineering_workshop.prompts.prompt_templates import (
    create_text_prompt,
)


def main():
    load_dotenv()

    model = create_chat_model()
    output_parser = StrOutputParser()

    # Step 1: Generate an explanation.
    explanation_prompt = create_text_prompt(
        """
        You are an experienced Python tutor.

        Explain the following Python concept clearly:
        {concept}
        """
    )

    explanation_chain = (explanation_prompt | model | output_parser).with_config(
        {"run_name": "GenerateExplanation"}
    )

    # Step 2: Generate a practical example.
    example_prompt = create_text_prompt(
        """
        You are an experienced Python tutor.

        Python concept: {concept}

        Explanation:
        {explanation}

        Provide a practical Python code example demonstrating
        this concept. Explain how the code works.
        """
    )

    example_chain = (example_prompt | model | output_parser).with_config(
        {"run_name": "GenerateExample"}
    )

    # Step 3: Generate a summary.
    summary_prompt = create_text_prompt(
        """
        Summarise the following Python learning material.

        Concept: {concept}

        Explanation:
        {explanation}

        Practical example:
        {example}

        Provide five important takeaways.
        """
    )

    summary_chain = (summary_prompt | model | output_parser).with_config(
        {"run_name": "GenerateSummary"}
    )

    # Compose the multi-step workflow.
    workflow = (
        RunnablePassthrough.assign(explanation=explanation_chain)
        | RunnablePassthrough.assign(example=example_chain)
        | RunnablePassthrough.assign(summary=summary_chain)
    ).with_config({"run_name": "PythonLearningWorkflow"})

    # Execute the complete workflow.
    result = workflow.invoke({"concept": "Python decorators"})

    # Display the results.
    print("\n========== PYTHON LEARNING WORKFLOW ==========")

    print("\n--- Explanation ---")
    print(result["explanation"])

    print("\n--- Practical Example ---")
    print(result["example"])

    print("\n--- Summary ---")
    print(result["summary"])


if __name__ == "__main__":
    main()


# PythonLearningWorkflow
# │
# ├── GenerateExplanation
# │   ├── Prompt
# │   ├── Gemini
# │   └── OutputParser
# │
# ├── GenerateExample
# │   ├── Prompt
# │   ├── Gemini
# │   └── OutputParser
# │
# └── GenerateSummary
#     ├── Prompt
#     ├── Gemini
#     └── OutputParser
