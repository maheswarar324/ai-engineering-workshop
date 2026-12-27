"""Demonstrate Gemini evaluation generation with another dataset example.

Uses the second evaluation dataset example.
Requires GEMINI_API_KEY to be configured.

Run with:
    uv run python examples/evaluation_generation_dataset_demo.py
"""

from ai_engineering_workshop.evaluation.dataset import EVALUATION_DATASET
from ai_engineering_workshop.evaluation.generation import (
    generate_evaluation_response,
)
from ai_engineering_workshop.gemini_client import create_gemini_client
from ai_engineering_workshop.gemini_service import GeminiService

example = EVALUATION_DATASET[1]

print(f"Evaluation ID: {example.evaluation_id}")
print(f"Question: {example.question}")

client = create_gemini_client()
service = GeminiService(client)

response = generate_evaluation_response(example, service)

print(f"\nGenerated answer:\n{response.generation_result.text}")

result = response.generation_result

print("\nToken usage:")
print(f"Prompt: {result.prompt_token_count}")
print(f"Candidates: {result.candidates_token_count}")
print(f"Thoughts: {result.thoughts_token_count}")
print(f"Total: {result.total_token_count}")
