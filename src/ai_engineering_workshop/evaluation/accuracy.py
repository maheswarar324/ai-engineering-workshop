def calculate_accuracy(
    expected: list[str],
    actual: list[str],
) -> float:
    """Calculate the percentage of predictions matching expected outputs."""
    if len(expected) != len(actual):
        raise ValueError("Expected and actual lists must have the same length.")

    if not expected:
        return 0.0

    correct_count = sum(
        expected_value == actual_value
        for expected_value, actual_value in zip(expected, actual)
    )

    return correct_count / len(expected) * 100
