# uv run python examples/output_parser_demo.py

from dotenv import load_dotenv
from langchain_core.output_parsers import (
    JsonOutputParser,
    PydanticOutputParser,
    StrOutputParser,
)
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from ai_engineering_workshop.integrations.langchain_chat_model import (
    create_chat_model,
)

# --------------------------------------------------
# 1. Define the expected structured response
# --------------------------------------------------


class Employee(BaseModel):
    name: str = Field(description="Employee name")
    age: int = Field(description="Employee age")
    role: str = Field(description="Employee job role")


def main():
    load_dotenv()

    # --------------------------------------------------
    # 2. String output parser
    # --------------------------------------------------

    print("\n========== STRING OUTPUT PARSER ==========")

    str_parser = StrOutputParser()

    result = str_parser.invoke("Python is a programming language.")

    print(f"Result: {result}")
    print(f"Result type: {type(result)}")

    # --------------------------------------------------
    # 3. JSON output parser
    # --------------------------------------------------

    print("\n========== JSON OUTPUT PARSER ==========")

    json_parser = JsonOutputParser()

    json_response = """
    {
        "name": "Alice",
        "age": 30,
        "role": "Software Engineer"
    }
    """

    json_result = json_parser.parse(json_response)

    print(f"Result: {json_result}")
    print(f"Result type: {type(json_result)}")
    print(f"Employee name: {json_result['name']}")

    # --------------------------------------------------
    # 4. Pydantic output parser
    # --------------------------------------------------

    print("\n========== PYDANTIC OUTPUT PARSER ==========")

    pydantic_parser = PydanticOutputParser(pydantic_object=Employee)

    pydantic_result = pydantic_parser.parse(json_response)

    print(f"Result: {pydantic_result}")
    print(f"Result type: {type(pydantic_result)}")
    print(f"Employee name: {pydantic_result.name}")
    print(f"Employee age: {pydantic_result.age}")

    # --------------------------------------------------
    # 5. Inspect formatting instructions
    # --------------------------------------------------

    print("\n========== FORMAT INSTRUCTIONS ==========")

    format_instructions = pydantic_parser.get_format_instructions()

    print(format_instructions)

    # --------------------------------------------------
    # 6. Integrate Pydantic parser with LCEL and Gemini
    # --------------------------------------------------

    print("\n========== PYDANTIC LCEL WORKFLOW ==========")

    model = create_chat_model()

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "Extract employee information from the "
                    "provided text.\n"
                    "Return structured data following these "
                    "instructions:\n{format_instructions}"
                ),
            ),
            (
                "human",
                "Extract the employee information:\n{text}",
            ),
        ]
    )

    chain = prompt | model | pydantic_parser

    result = chain.invoke(
        {
            "format_instructions": format_instructions,
            "text": ("Alice is a 30-year-old Software Engineer."),
        }
    )

    print(f"\nResult: {result}")
    print(f"Result type: {type(result)}")
    print(f"Employee name: {result.name}")
    print(f"Employee age: {result.age}")
    print(f"Employee role: {result.role}")

    assert isinstance(result, Employee)


if __name__ == "__main__":
    main()
