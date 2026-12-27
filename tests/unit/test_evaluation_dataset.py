from ai_engineering_workshop.evaluation.dataset import EVALUATION_DATASET
from ai_engineering_workshop.models.evaluation_example import EvaluationExample


def test_evaluation_dataset_contains_ten_examples():
    assert len(EVALUATION_DATASET) == 10


def test_evaluation_dataset_contains_unique_ids():
    ids = [example.id for example in EVALUATION_DATASET]

    assert len(ids) == len(set(ids))


def test_evaluation_dataset_contains_evaluation_examples():
    assert all(isinstance(example, EvaluationExample) for example in EVALUATION_DATASET)


def test_evaluation_examples_have_required_fields():
    for example in EVALUATION_DATASET:
        assert example.id
        assert example.question
        assert example.reference_answer
        assert example.expected_concepts
        assert example.evaluation_criteria


def test_evaluation_criteria_are_valid():
    valid_criteria = {
        "correctness",
        "relevance",
        "completeness",
        "faithfulness",
    }

    for example in EVALUATION_DATASET:
        assert set(example.evaluation_criteria).issubset(valid_criteria)
