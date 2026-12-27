def calculate_concept_coverage(
    expected_concepts: tuple[str, ...],
    response: str,
) -> float:
    """Calculate the percentage of expected concepts present in a response."""
    if not expected_concepts:
        return 0.0

    response_lower = response.lower()

    covered_count = sum(
        concept.lower() in response_lower for concept in expected_concepts
    )

    return covered_count / len(expected_concepts) * 100
