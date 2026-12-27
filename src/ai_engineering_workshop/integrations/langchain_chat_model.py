from langchain_google_genai import ChatGoogleGenerativeAI

from ai_engineering_workshop.config.model_config import GEMINI_MODEL


def create_chat_model(
    *,
    model_name: str = GEMINI_MODEL,
    temperature: float = 0.2,
) -> ChatGoogleGenerativeAI:
    """Create a configured Gemini chat model."""

    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=temperature,
    )


def generate_response(model, messages):
    """Generate a response using the supplied chat model."""

    return model.invoke(messages)


def stream_response(model, messages):
    """Stream a response using the supplied chat model."""

    return model.stream(messages)


def generate_batch_responses(model, batch_messages):
    """Generate responses for multiple inputs using the supplied chat model."""

    return model.batch(batch_messages)
