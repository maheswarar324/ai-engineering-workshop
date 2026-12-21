import pytest

from ai_engineering_workshop.evaluation.accuracy import calculate_accuracy
from ai_engineering_workshop.evaluation.consistency import calculate_consistency
from ai_engineering_workshop.evaluation.output_validation import validate_json_output

# Consistency evaluation


@pytest.mark.parametrize(
    ("responses", "expected"),
    [
        (["positive", "positive", "positive"], 100.0),
        (["positive", "negative", "positive", "neutral", "positive", "negative"], 50.0),
        (["positive", "negative", "neutral"], pytest.approx(100 / 3)),
        ([], 0.0),
    ],
)
def test_calculate_consistency(responses, expected):
    assert calculate_consistency(responses) == expected


# Accuracy evaluation


@pytest.mark.parametrize(
    ("expected", "actual", "result"),
    [
        (["positive", "negative"], ["positive", "negative"], 100.0),
        (["positive", "negative"], ["positive", "positive"], 50.0),
        (["positive", "negative"], ["neutral", "neutral"], 0.0),
        ([], [], 0.0),
    ],
)
def test_calculate_accuracy(expected, actual, result):
    assert calculate_accuracy(expected, actual) == result


def test_calculate_accuracy_raises_error_when_list_lengths_differ():
    with pytest.raises(ValueError, match="same length"):
        calculate_accuracy(["positive"], ["positive", "negative"])


# Structured output validation


def test_validate_json_output_returns_true_for_valid_json_with_required_keys():
    response = '{"sentiment": "positive", "confidence": 0.95}'

    assert validate_json_output(response, {"sentiment", "confidence"}) is True


def test_validate_json_output_returns_false_when_required_key_is_missing():
    response = '{"sentiment": "positive"}'

    assert validate_json_output(response, {"sentiment", "confidence"}) is False


def test_validate_json_output_returns_false_for_invalid_json():
    response = '{"sentiment": "positive"'

    assert validate_json_output(response, {"sentiment"}) is False


def test_validate_json_output_returns_false_when_json_is_not_an_object():
    response = '["positive", "negative"]'

    assert validate_json_output(response, {"sentiment"}) is False
