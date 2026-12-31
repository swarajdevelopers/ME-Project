"""Unit tests for src.quiz with a mocked Ollama client."""

import json
from unittest.mock import MagicMock, patch

import pytest

from src.quiz import _build_schema, generate_mcqs


def _sample_payload(count: int = 2) -> str:
    """Return a valid JSON payload string matching the quiz schema."""
    questions = [
        {
            "question": f"Sample question {i}?",
            "options": [f"A{i}", f"B{i}", f"C{i}", f"D{i}"],
            "answer": f"A{i}",
            "explanation": f"A{i} is correct because it is option A.",
        }
        for i in range(1, count + 1)
    ]
    return json.dumps({"questions": questions})


def _mock_response(content: str) -> dict:
    """Build a dict matching ollama.Client.chat's response structure."""
    return {"message": {"content": content}}


def test_generate_mcqs_valid_output() -> None:
    """Valid structured output on first attempt returns parsed questions."""
    mock_client = MagicMock()
    mock_client.chat.return_value = _mock_response(_sample_payload(count=2))

    with patch("src.quiz.Client", return_value=mock_client):
        result = generate_mcqs("Operating Systems", level="Beginner", count=2)

    assert len(result) == 2
    assert result[0]["answer"] in result[0]["options"]
    assert mock_client.chat.call_count == 1
    call_kwargs = mock_client.chat.call_args.kwargs
    assert call_kwargs["format"] == _build_schema(2)


def test_generate_mcqs_retries_after_broken_json() -> None:
    """Broken JSON on attempt 1 triggers a retry and succeeds on attempt 2."""
    mock_client = MagicMock()
    mock_client.chat.side_effect = [
        _mock_response('{"questions": [{"question": "broken"'),
        _mock_response(_sample_payload(count=2)),
    ]

    with patch("src.quiz.Client", return_value=mock_client):
        result = generate_mcqs("Computer Networks", level="Intermediate", count=2)

    assert len(result) == 2
    assert mock_client.chat.call_count == 2


def test_generate_mcqs_repeated_failure_raises_clear_error() -> None:
    """Invalid output on all 3 attempts raises a clear RuntimeError."""
    bad_payload = json.dumps(
        {
            "questions": [
                {
                    "question": "Q1?",
                    "options": ["A", "B", "C", "D"],
                    "answer": "Not in options",
                    "explanation": "Bad answer.",
                }
            ]
        }
    )
    mock_client = MagicMock()
    mock_client.chat.return_value = _mock_response(bad_payload)

    with patch("src.quiz.Client", return_value=mock_client):
        with pytest.raises(RuntimeError, match="after 3 attempts"):
            generate_mcqs("DBMS", level="Beginner", count=1)

    assert mock_client.chat.call_count == 3
