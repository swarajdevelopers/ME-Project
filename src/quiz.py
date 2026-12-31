import json, re
from langchain_community.llms import Ollama
from src.config import OLLAMA_MODEL, OLLAMA_BASE_URL

def generate_mcqs(topic: str, level: str = "Beginner", count: int = 5):
    prompt = f"""Create exactly {count} multiple-choice questions about {topic} for a {level} Computer Engineering student.
Return ONLY valid JSON array. Each item must have:
question (string), options (array of exactly four strings), answer (exactly one option string), explanation (string).
Do not include markdown fences."""
    llm = Ollama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, temperature=0.3)
    raw = llm.invoke(prompt)
    match = re.search(r"\[.*\]", raw, re.S)
    if not match:
        raise ValueError("The model did not return valid JSON. Please try again.")
    data = json.loads(match.group(0))
    if len(data) != count:
        raise ValueError("The model returned an unexpected number of questions.")
    for q in data:
        if len(q.get("options", [])) != 4 or q.get("answer") not in q.get("options", []):
            raise ValueError("Generated question format is invalid.")
    return data
