import json


def validate_json_output(
    response: str,
    required_keys: set[str],
) -> bool:
    """Check whether an LLM response is valid JSON with required keys."""
    try:
        data = json.loads(response)
    except (json.JSONDecodeError, TypeError):
        return False

    return isinstance(data, dict) and required_keys.issubset(data.keys())
