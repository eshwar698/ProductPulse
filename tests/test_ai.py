
import json
from unittest.mock import MagicMock, patch
from urllib.error import URLError

import pytest

from src.ai.ollama_client import (
    OllamaError,
    generate_response,
)
from src.ai.explainer import (
    _build_context,
    explain_insight,
    explain_recommendation,
)


def create_mock_response(content):
    """Create a response mock compatible with a context manager."""
    mock_response = MagicMock()

    mock_response.read.return_value = json.dumps({
        "message": {
            "role": "assistant",
            "content": content,
        }
    }).encode("utf-8")

    # Ensure `with urlopen(...) as response` uses this mock.
    mock_response.__enter__.return_value = mock_response

    return mock_response


def test_generate_response_returns_model_content():
    mock_response = create_mock_response(
        "This is a test explanation."
    )

    with patch(
        "src.ai.ollama_client.urlopen",
        return_value=mock_response,
    ):
        result = generate_response([
            {"role": "user", "content": "Explain adoption."}
        ])

    assert result == "This is a test explanation."


def test_generate_response_uses_configured_model():
    mock_response = create_mock_response("Working.")

    with patch(
        "src.ai.ollama_client.urlopen",
        return_value=mock_response,
    ) as mocked_urlopen:

        generate_response(
            [{"role": "user", "content": "Test."}],
            model="qwen3:4b-instruct",
        )

    request = mocked_urlopen.call_args.args[0]
    payload = json.loads(request.data.decode("utf-8"))

    assert payload["model"] == "qwen3:4b-instruct"
    assert payload["stream"] is False


def test_generate_response_handles_connection_failure():
    with patch(
        "src.ai.ollama_client.urlopen",
        side_effect=URLError("Connection refused"),
    ):
        with pytest.raises(OllamaError):
            generate_response([
                {"role": "user", "content": "Test."}
            ])


def test_generate_response_handles_empty_content():
    mock_response = create_mock_response("")

    with patch(
        "src.ai.ollama_client.urlopen",
        return_value=mock_response,
    ):
        with pytest.raises(OllamaError):
            generate_response([
                {"role": "user", "content": "Test."}
            ])


def test_context_only_contains_allowed_insight_fields():
    insight = {
        "id": "inactive_users",
        "title": "A notable share of users is inactive",
        "evidence": "240 of 2,000 users.",
        "severity": "Attention",
        "internal_field": "Should not be passed to AI.",
    }

    context = json.loads(_build_context(insight, "insight"))

    assert context["id"] == "inactive_users"
    assert "internal_field" not in context


def test_invalid_context_type_is_rejected():
    with pytest.raises(ValueError):
        _build_context({}, "unknown")


def test_explain_insight_calls_ai_service():
    insight = {
        "id": "inactive_users",
        "category": "User Engagement",
        "title": "A notable share of users is inactive",
        "description": "Some users had no recent feature usage.",
        "evidence": "240 of 2,000 users.",
        "severity": "Attention",
    }

    with patch(
        "src.ai.explainer.generate_response",
        return_value="Test insight explanation.",
    ) as mocked:

        result = explain_insight(insight)

    assert result == "Test insight explanation."
    assert mocked.called


def test_explain_recommendation_calls_ai_service():
    recommendation = {
        "title": "Investigate inactive user behaviour",
        "category": "User Engagement",
        "priority": "High",
        "effort": "Medium",
        "impact": "Potentially High",
        "action": "Investigate inactive users.",
        "reason": "A notable share of users is inactive.",
        "metric": "30-day active user rate",
        "evidence": "240 of 2,000 users.",
        "linked_insight": "A notable share of users is inactive",
    }

    with patch(
        "src.ai.explainer.generate_response",
        return_value="Test recommendation explanation.",
    ) as mocked:

        result = explain_recommendation(recommendation)

    assert result == "Test recommendation explanation."
    assert mocked.called
