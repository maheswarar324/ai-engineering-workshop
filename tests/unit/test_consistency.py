from ai_engineering_workshop.evaluation.consistency import (
    calculate_consistency,
)


def test_calculate_consistency_returns_100_when_all_responses_are_identical():
    responses = ["positive", "positive", "positive"]

    result = calculate_consistency(responses)

    assert result == 100.0
