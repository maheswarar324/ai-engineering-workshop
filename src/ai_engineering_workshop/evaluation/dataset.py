from ai_engineering_workshop.models.evaluation_example import (
    EvaluationExample,
)

EVALUATION_DATASET: tuple[EvaluationExample, ...] = (
    EvaluationExample(
        id="EVAL-001",
        question="What is a Python decorator?",
        reference_answer=(
            "A decorator is a function that wraps another function "
            "to extend or modify its behaviour without changing "
            "its original source code."
        ),
        expected_concepts=("function", "wraps another function", "behaviour"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-002",
        question="What is a Python generator?",
        reference_answer=(
            "A generator is an iterator that produces values lazily, "
            "typically using the yield keyword."
        ),
        expected_concepts=("iterator", "yield", "lazy evaluation"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-003",
        question="What is a Python list comprehension?",
        reference_answer=(
            "A list comprehension is a concise way to create a list "
            "from an iterable using an expression, with optional "
            "filtering conditions."
        ),
        expected_concepts=("list", "iterable", "expression"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-004",
        question="What is the difference between a list and a tuple?",
        reference_answer=(
            "A list is mutable, meaning its elements can be changed "
            "after creation. A tuple is immutable."
        ),
        expected_concepts=("list", "tuple", "mutable", "immutable"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-005",
        question="How does exception handling work in Python?",
        reference_answer=(
            "Python uses try and except blocks to handle exceptions. "
            "An optional else block runs when no exception occurs, "
            "and finally runs regardless of whether an exception occurs."
        ),
        expected_concepts=("try", "except", "finally"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-006",
        question="What is a Python context manager?",
        reference_answer=(
            "A context manager manages setup and cleanup operations "
            "around a block of code, commonly used with the with statement."
        ),
        expected_concepts=("context manager", "with statement", "cleanup"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-007",
        question="What is the difference between == and is in Python?",
        reference_answer=(
            "The == operator compares values for equality, whereas "
            "the is operator checks whether two references point "
            "to the same object."
        ),
        expected_concepts=("value equality", "object identity"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-008",
        question="What are *args and **kwargs in Python?",
        reference_answer=(
            "*args collects additional positional arguments into a tuple, "
            "whereas **kwargs collects additional keyword arguments "
            "into a dictionary."
        ),
        expected_concepts=(
            "positional arguments",
            "tuple",
            "keyword arguments",
            "dictionary",
        ),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-009",
        question="What is a lambda function in Python?",
        reference_answer=(
            "A lambda function is a small anonymous function defined "
            "using the lambda keyword. It contains a single expression."
        ),
        expected_concepts=("anonymous function", "lambda keyword", "single expression"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
    EvaluationExample(
        id="EVAL-010",
        question="What is the difference between shallow copy and deep copy?",
        reference_answer=(
            "A shallow copy creates a new outer object but retains "
            "references to nested objects. A deep copy recursively "
            "copies nested objects as well."
        ),
        expected_concepts=("shallow copy", "deep copy", "nested objects"),
        evaluation_criteria=("correctness", "relevance", "completeness"),
    ),
)
