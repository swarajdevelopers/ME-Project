"""Multiple-choice quiz generation using Ollama structured outputs."""

import json
from typing import Any

from ollama import Client

from src.config import OLLAMA_BASE_URL, OLLAMA_MODEL

MAX_RETRIES = 2  # Up to 3 total attempts (1 initial + 2 retries).


def _build_schema(count: int) -> dict[str, Any]:
    """Build the JSON Schema that constrains Ollama's quiz output."""
    return {
        "type": "object",
        "properties": {
            "questions": {
                "type": "array",
                "minItems": count,
                "maxItems": count,
                "items": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string"},
                        "options": {
                            "type": "array",
                            "items": {"type": "string"},
                            "minItems": 4,
                            "maxItems": 4,
                        },
                        "answer": {"type": "string"},
                        "explanation": {"type": "string"},
                    },
                    "required": ["question", "options", "answer", "explanation"],
                },
            }
        },
        "required": ["questions"],
    }


def _validate_questions(raw: str, count: int) -> list[dict[str, Any]]:
    """Parse raw JSON text from Ollama and validate every question."""
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        raise ValueError("Response must be a JSON object with a 'questions' list.")

    questions = data["questions"]
    if len(questions) != count:
        raise ValueError(f"Expected {count} questions, got {len(questions)}.")

    validated: list[dict[str, Any]] = []
    for index, item in enumerate(questions, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Question {index} is not an object.")

        question_text = item.get("question")
        options = item.get("options")
        answer = item.get("answer")
        explanation = item.get("explanation")

        if not isinstance(question_text, str) or not question_text.strip():
            raise ValueError(f"Question {index} has empty question text.")
        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError(f"Question {index} has empty explanation.")
        if not isinstance(options, list) or len(options) != 4:
            raise ValueError(f"Question {index} must have exactly 4 options.")
        if not all(isinstance(opt, str) and opt.strip() for opt in options):
            raise ValueError(f"Question {index} contains an empty or invalid option.")
        if len(set(opt.strip() for opt in options)) != 4:
            raise ValueError(f"Question {index} contains duplicate options.")
        if not isinstance(answer, str) or answer not in options:
            raise ValueError(f"Question {index} answer must exactly match one option.")

        validated.append(
            {
                "question": question_text.strip(),
                "options": options,
                "answer": answer,
                "explanation": explanation.strip(),
            }
        )

    return validated


def generate_mcqs(
    topic: str,
    level: str = "Beginner",
    count: int = 5,
) -> list[dict[str, Any]]:
    """Generate and validate multiple-choice questions via Ollama structured output.

    Retries up to MAX_RETRIES additional times if the model returns malformed
    JSON or questions that fail validation.
    """
    if count < 1:
        raise ValueError("Number of questions must be at least 1.")

    schema = _build_schema(count)
    client = Client(host=OLLAMA_BASE_URL)
    base_prompt = (
        f"Create exactly {count} multiple-choice questions about '{topic}' "
        f"for a {level} Computer Engineering student. "
        "Each question must have exactly 4 distinct options, an 'answer' that "
        "exactly matches one of the 4 options, and a brief explanation."
    )

    last_error: Exception | None = None
    total_attempts = 1 + MAX_RETRIES

    for attempt in range(1, total_attempts + 1):
        prompt = base_prompt
        if attempt > 1 and last_error is not None:
            prompt = (
                f"{base_prompt}\n"
                f"Your previous output was invalid ({last_error}). "
                f"Return valid JSON matching the schema with exactly {count} questions "
                "and 4 distinct options each, where 'answer' matches one option verbatim."
            )

        try:
            response = client.chat(
                model=OLLAMA_MODEL,
                messages=[{"role": "user", "content": prompt}],
                format=schema,
                options={"temperature": 0.3},
            )
            content = response["message"]["content"]
            return _validate_questions(content, count)
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            last_error = exc
        except Exception as exc:
            raise RuntimeError(
                f"Could not generate quiz from Ollama ({OLLAMA_MODEL} at {OLLAMA_BASE_URL}): {exc}"
            ) from exc

    raise RuntimeError(
        f"Quiz generation failed after {total_attempts} attempts because the model "
        f"returned invalid output. Last error: {last_error}. Please try again."
    )
