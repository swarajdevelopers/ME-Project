# AGENTS.md

## Project
Context-aware RAG tutor with learner-state modelling for Computer Engineering students.
This is an M.E. research project. Correctness and reproducibility matter more than features.
I must be able to explain every part of the code in a viva.

## Stack
- Python 3.11, in a virtual environment (`.venv`)
- Streamlit for the UI
- LangChain, Sentence Transformers, ChromaDB
- Ollama for the local LLM
- pytest for tests

Ask before adding a new library or replacing any of these.

## Commands
- Install: `pip install -r requirements.txt`
- Run: `streamlit run app.py`
- Test: `python -m pytest -q`

## Structure
- `app.py`: Streamlit UI only
- `src/`: all logic (retrieval, tutor, quiz, learner state, config)
- `tests/`: one test file per module in `src/`
- `docs/`: report and presentation (do not edit unless asked)

## How to work
1. Do only the task I give. Do not start the next one.
2. Before coding, show a short plan and the files you will change. Wait for my approval.
3. Make small changes. Do not rewrite working files without a reason.
4. If the task is unclear, ask one question instead of guessing.
5. After coding, run the tests and show the real output.
6. If something fails twice, stop and explain the problem.
7. End with: what changed, how I can check it, and anything still broken.

## Code rules
- Use type hints and short docstrings.
- Prefer simple, readable code over clever code.
- Keep settings in `src/config.py`, loaded from `.env`.
- No business logic inside `app.py`.
- Keep Streamlit data that must survive reruns in `st.session_state`.
- Handle errors with a clear message to the user. Never silently ignore them.

## Testing rules
- Add tests for every new behaviour.
- Tests must not need Ollama or the internet; mock the model and embeddings.
- Never delete, skip or weaken a test to make it pass.

## Research honesty
- Never invent results, metrics, datasets or citations.
- Never fill the report with numbers that did not come from a real run.
- Set random seeds where possible and record model names and settings.
- Quiz questions and tutor answers must be traceable to course material.

## Safety
- Never commit `.env`, `.venv`, `chroma_db/` or student data.
- Ask before deleting files, clearing the database or running destructive commands.
- Do not send course files or student data to external services.

## Communication
- Explain in plain language, and define new technical terms.