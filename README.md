# Context-Aware RAG-Based Personalized AI Tutor

M.E. Computer Engineering research prototype.

## 1. Features
- Upload PDF/TXT/Markdown course materials and index them in ChromaDB.
- Retrieve relevant chunks and generate grounded explanations using a local Ollama LLM.
- Maintain a simple learner profile and update a mastery estimate after quizzes.
- Generate topic-based MCQs using Ollama structured outputs (JSON Schema) with validation and retries, and show feedback.
- Display basic learning analytics.

## 2. Prerequisites
- **Python 3.11** (verified on Windows with `Python 3.11.9` via `py -3.11`).
- **Git** installed and available on `PATH`.
- **Ollama** installed and running locally on `http://localhost:11434`.
- Pull a local model:
  ```powershell
  ollama pull llama3.2:3b
  ```
  *(Note: `.env.example` defaults to `llama3.1:8b`; set `OLLAMA_MODEL` in `.env` to match the model you pulled.)*
- Ensure sufficient RAM/VRAM for the selected model.

## 3. Setup

### Windows (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
Copy-Item .env.example .env
```
*(Use `requirements.lock.txt` on Windows for exact verified package versions; `requirements.txt` contains the flexible version ranges.)*
Then edit `.env` and set the model you pulled (for example):
```env
OLLAMA_MODEL=llama3.2:3b
```

*(If PowerShell blocks script activation, you can run commands directly using `.\.venv\Scripts\python.exe` and `.\.venv\Scripts\streamlit.exe`.)*

### macOS / Linux
```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

### Verify Ollama model (optional)
```powershell
ollama list
```
If `ollama list` hangs in your terminal on Windows, you can check downloaded models via the local API:
```powershell
Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 3 | ForEach-Object { $_.models.name }
```

## 4. Run
With `.venv` activated:
```powershell
streamlit run app.py
```
Or directly on Windows without activating:
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Open the local URL printed by Streamlit (by default `http://localhost:8501`). Upload course material in the **Course material** tab before asking course-specific questions.

## 5. Run tests
Tests mock external dependencies so they do not require Ollama or internet access.
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
*(Or `python -m pytest -q` when `.venv` is activated.)*

## 6. Architecture
1. Ingestion: PDF/TXT/MD loader.
2. Chunking: recursive character splitter (900 chars, 150 overlap).
3. Embeddings: Sentence Transformers `all-MiniLM-L6-v2`.
4. Vector store: ChromaDB (`./chroma_db`).
5. Retrieval: top-4 similarity search.
6. Tutor generation: Ollama-hosted LLM (configurable via `.env`).
7. Quiz generation: `ollama.Client.chat` with JSON Schema structured output, strict validation, and up to 2 retries.
8. Learner state: quiz performance, mastery heuristic and level.
9. UI: Streamlit.

## 7. Research limitations / next steps
- The mastery update is a prototype heuristic, not a validated learner model.
- Quiz questions are not yet grounded in retrieved course material.
- Evaluate retrieval quality (Recall@k / MRR), answer faithfulness, latency, usability and learning gain.
- Add authentication, persistent per-student profiles, instructor controls and privacy safeguards before deployment.
- Compare against a non-personalized RAG baseline and a keyword-search baseline.
- Record dataset, prompts, model versions and experimental settings for reproducibility.

## 8. Project structure
```text
.env.example
.gitignore
AGENTS.md
app.py
requirements.lock.txt
requirements.txt
src/
  config.py
  knowledge_base.py
  tutor.py
  learner_state.py
  quiz.py
tests/
  test_learner_state.py
  test_quiz.py
docs/
  Project_Report.docx
  Project_Presentation.pptx
```
