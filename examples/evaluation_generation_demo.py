"""Demonstrate Gemini evaluation response generation.

Uses the first evaluation dataset example.
Requires GEMINI_API_KEY to be configured.

Run with:
    uv run python examples/evaluation_generation_demo.py
"""

from ai_engineering_workshop.evaluation.dataset import EVALUATION_DATASET
from ai_engineering_workshop.evaluation.generation import (
    generate_evaluation_response,
)
from ai_engineering_workshop.gemini_client import create_gemini_client
from ai_engineering_workshop.gemini_service import GeminiService

example = EVALUATION_DATASET[0]

client = create_gemini_client()
service = GeminiService(client)

response = generate_evaluation_response(example, service)

print(f"Evaluation ID: {response.evaluation_id}")
print(f"Question: {example.question}")
print(f"Generated answer: {response.generation_result.text}")
print("\nToken usage:")
print(f"Prompt: {response.generation_result.prompt_token_count}")
print(f"Candidates: {response.generation_result.candidates_token_count}")
print(f"Thoughts: {response.generation_result.thoughts_token_count}")
print(f"Total: {response.generation_result.total_token_count}")
