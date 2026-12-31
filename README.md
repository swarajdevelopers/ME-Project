# Context-Aware RAG-Based Personalized AI Tutor

M.E. Computer Engineering research prototype.

## 1. Features
- Upload PDF/TXT/Markdown course materials and index them in ChromaDB.
- Retrieve relevant chunks and generate grounded explanations using a local Ollama LLM.
- Maintain a simple learner profile and update a mastery estimate after quizzes.
- Generate topic-based MCQs and show feedback.
- Display basic learning analytics.

## 2. Prerequisites
- Python 3.10 or 3.11 recommended.
- Ollama installed and running locally.
- Pull a model: `ollama pull llama3.1:8b`
- Ensure sufficient RAM/VRAM for the selected model.

## 3. Setup
```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

## 4. Run
```bash
streamlit run app.py
```
Open the local URL printed by Streamlit. Upload course material in the Course material tab before asking course-specific questions.

## 5. Run tests
```bash
pytest -q
```

## 6. Architecture
1. Ingestion: PDF/TXT/MD loader.
2. Chunking: recursive character splitter (900 chars, 150 overlap).
3. Embeddings: Sentence Transformers all-MiniLM-L6-v2.
4. Vector store: ChromaDB.
5. Retrieval: top-4 similarity search.
6. Generation: Ollama-hosted Llama 3.1 (configurable).
7. Learner state: quiz performance, mastery heuristic and level.
8. UI: Streamlit.

## 7. Research limitations / next steps
- The mastery update is a prototype heuristic, not a validated learner model.
- Evaluate retrieval quality (Recall@k / MRR), answer faithfulness, latency, usability and learning gain.
- Add authentication, persistent per-student profiles, instructor controls and privacy safeguards before deployment.
- Compare against a non-personalized RAG baseline and a keyword-search baseline.
- Record dataset, prompts, model versions and experimental settings for reproducibility.

## 8. Project structure
```text
app.py
src/
  config.py
  knowledge_base.py
  tutor.py
  learner_state.py
  quiz.py
tests/
  test_learner_state.py
docs/
  Project_Report.docx
  Project_Presentation.pptx
```
