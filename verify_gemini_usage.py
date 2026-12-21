from ai_engineering_workshop.gemini_client import create_gemini_client
from ai_engineering_workshop.gemini_service import GeminiService


def main() -> None:
    client = create_gemini_client()
    service = GeminiService(client)

    result = service.generate_text(
        "Explain how a Large Language Model processes a prompt "
        "and generates a response. Provide a concise explanation "
        "covering tokenisation, inference and output generation.",
        temperature=0.7,
        max_output_tokens=600,
    )

    print("\nGenerated response:")
    print(result.text)

    print("\nToken usage:")

    print(f"Prompt tokens:     {result.prompt_token_count}")
    print(f"candidates tokens:     {result.candidates_token_count}")
    print(f"thoughts tokens:     {result.thoughts_token_count}")
    print(f"total tokens:     {result.total_token_count}")


if __name__ == "__main__":
    main()
