import pytest
from langchain_core.messages import AIMessage
from langchain_core.output_parsers import (
    JsonOutputParser,
    PydanticOutputParser,
    StrOutputParser,
)
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, Field


class Employee(BaseModel):
    name: str = Field(description="Employee name")
    age: int = Field(description="Employee age")
    role: str = Field(description="Employee job role")


def test_str_output_parser_returns_string():
    parser = StrOutputParser()

    response = AIMessage(content="The average sales are 25000.")

    result = parser.invoke(response)

    assert result == "The average sales are 25000."
    assert isinstance(result, str)


def test_lcel_chain_returns_string():
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "You are a Python tutor."),
            ("human", "Explain {concept}."),
        ]
    )

    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(content="Generators produce values lazily.")
    )

    chain = prompt | fake_model | StrOutputParser()

    result = chain.invoke({"concept": "generators"})

    assert result == "Generators produce values lazily."
    assert isinstance(result, str)


def test_json_output_parser_returns_dictionary():
    parser = JsonOutputParser()

    response = AIMessage(
        content='{"name": "Alice", "age": 30, "role": "Software Engineer"}'
    )

    result = parser.invoke(response)

    assert isinstance(result, dict)
    assert result["name"] == "Alice"
    assert result["age"] == 30
    assert result["role"] == "Software Engineer"


from langchain_core.exceptions import OutputParserException


def test_json_output_parser_rejects_non_json_text():
    parser = JsonOutputParser()

    response = AIMessage(content="This is not valid JSON.")

    with pytest.raises(OutputParserException):
        parser.invoke(response)


def test_json_output_parser_handles_incomplete_json():
    parser = JsonOutputParser()

    response = AIMessage(content='{"name": "Alice", "age": 30')

    result = parser.invoke(response)

    assert isinstance(result, dict)
    assert result["name"] == "Alice"
    assert result["age"] == 30


def test_pydantic_output_parser_returns_model():
    parser = PydanticOutputParser(pydantic_object=Employee)

    response = """
    {
        "name": "Alice",
        "age": 30,
        "role": "Software Engineer"
    }
    """

    result = parser.parse(response)

    assert isinstance(result, Employee)
    assert result.name == "Alice"
    assert result.age == 30
    assert result.role == "Software Engineer"


def test_pydantic_output_parser_validates_field_types():
    parser = PydanticOutputParser(pydantic_object=Employee)

    response = """
    {
        "name": "Alice",
        "age": "thirty",
        "role": "Software Engineer"
    }
    """

    with pytest.raises(ValueError):
        parser.parse(response)


def test_pydantic_output_parser_rejects_invalid_json():
    parser = PydanticOutputParser(pydantic_object=Employee)

    response = '{"name": "Alice", "age": 30'

    with pytest.raises(ValueError):
        parser.parse(response)


def test_pydantic_parser_provides_format_instructions():
    parser = PydanticOutputParser(pydantic_object=Employee)

    instructions = parser.get_format_instructions()

    assert isinstance(instructions, str)
    assert "name" in instructions
    assert "age" in instructions
    assert "role" in instructions


def test_pydantic_output_parser_integrates_with_lcel():
    parser = PydanticOutputParser(pydantic_object=Employee)

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Return employee information using:\n{format_instructions}",
            ),
            ("human", "{text}"),
        ]
    )

    fake_model = RunnableLambda(
        lambda prompt_value: AIMessage(
            content=('{"name": "Alice", "age": 30, "role": "Software Engineer"}')
        )
    )

    chain = prompt | fake_model | parser

    result = chain.invoke(
        {
            "format_instructions": parser.get_format_instructions(),
            "text": "Alice is a 30-year-old Software Engineer.",
        }
    )

    assert isinstance(result, Employee)
    assert result.name == "Alice"
    assert result.age == 30
    assert result.role == "Software Engineer"
