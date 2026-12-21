from collections import Counter


def calculate_consistency(responses: list[str]) -> float:
    """Calculate the percentage of responses agreeing with the majority."""
    if not responses:
        return 0.0

    counts = Counter(responses)
    majority_count = counts.most_common(1)[0][1]

    return majority_count / len(responses) * 100
