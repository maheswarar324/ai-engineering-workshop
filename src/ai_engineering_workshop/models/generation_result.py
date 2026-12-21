from dataclasses import dataclass


@dataclass
class GenerationResult:
    """Represents generated text and associated token usage."""

    text: str
    prompt_token_count: int | None = None
    candidates_token_count: int | None = None
    thoughts_token_count: int | None = None
    total_token_count: int | None = None
