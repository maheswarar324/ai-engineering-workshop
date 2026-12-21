from unittest.mock import Mock

import pytest

from ai_engineering_workshop import gemini_client


def test_create_gemini_client_when_api_key_exists(monkeypatch):
    # Arrange
    monkeypatch.setattr(gemini_client, "load_dotenv", lambda: None)
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")

    expected_client = Mock(spec=gemini_client.genai.Client)
    client_factory = Mock(return_value=expected_client)

    monkeypatch.setattr(
        gemini_client.genai,
        "Client",
        client_factory,
    )

    # Act
    actual_client = gemini_client.create_gemini_client()

    # Assert
    assert actual_client is expected_client
    client_factory.assert_called_once_with(api_key="test-api-key")


def test_create_gemini_client_when_api_key_is_missing(monkeypatch):
    # Arrange
    monkeypatch.setattr(gemini_client, "load_dotenv", lambda: None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="GEMINI_API_KEY environment variable is not configured.",
    ):
        gemini_client.create_gemini_client()
