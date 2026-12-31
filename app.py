import os, tempfile
import streamlit as st
import pandas as pd
import plotly.express as px
from src.knowledge_base import index_files
from src.tutor import answer_question
from src.learner_state import LearnerState, recommendation
from src.quiz import generate_mcqs

st.set_page_config(page_title="Context-Aware AI Tutor", page_icon="🎓", layout="wide")
st.title("🎓 Context-Aware RAG-Based Personalized AI Tutor")
st.caption("A research prototype for Computer Engineering education")

if "learner" not in st.session_state:
    st.session_state.learner = LearnerState()
if "history" not in st.session_state:
    st.session_state.history = []
if "quiz" not in st.session_state:
    st.session_state.quiz = None

with st.sidebar:
    st.header("Learner profile")
    st.session_state.learner.learner_name = st.text_input("Student name", st.session_state.learner.learner_name)
    st.session_state.learner.current_topic = st.text_input("Current topic", st.session_state.learner.current_topic)
    st.metric("Estimated mastery", f"{st.session_state.learner.mastery:.1f}%")
    st.metric("Learning level", st.session_state.learner.level)
    st.info(recommendation(st.session_state.learner))
    st.divider()
    st.caption("Local LLM: Ollama. Uploaded course files are indexed locally.")

tab1, tab2, tab3, tab4 = st.tabs(["📚 Course material", "💬 AI tutor", "📝 Adaptive quiz", "📊 Progress"])

with tab1:
    st.subheader("Build the course knowledge base")
    uploads = st.file_uploader("Upload PDF, TXT or Markdown files", type=["pdf", "txt", "md"], accept_multiple_files=True)
    if st.button("Index uploaded material", type="primary", disabled=not uploads):
        paths = []
        try:
            for up in uploads:
                suffix = os.path.splitext(up.name)[1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(up.getbuffer())
                    paths.append(tmp.name)
            with st.spinner("Extracting, chunking and embedding course material..."):
                chunks, _ = index_files(paths)
            st.success(f"Indexed {chunks} text chunks from {len(uploads)} file(s).")
        except Exception as e:
            st.error(f"Indexing failed: {e}")
        finally:
            for p in paths:
                if os.path.exists(p): os.remove(p)
    st.caption("Tip: start with one syllabus unit or a small set of lecture notes.")

with tab2:
    st.subheader("Ask your personalized tutor")
    question = st.text_area("Enter your question", placeholder="Explain the difference between supervised and unsupervised learning.")
    if st.button("Ask tutor", type="primary", disabled=not question.strip()):
        try:
            with st.spinner("Retrieving relevant material and generating an explanation..."):
                response, sources = answer_question(question, st.session_state.learner.level, st.session_state.learner.current_topic)
            st.session_state.history.append({"question": question, "answer": response})
            st.markdown(response)
            if sources:
                with st.expander("Retrieved sources"):
                    for s in sources:
                        st.write(f"• {os.path.basename(str(s['source']))} — page {s['page']}")
        except Exception as e:
            st.error(f"Tutor error: {e}. Check that the knowledge base is indexed and Ollama is running.")
    if st.session_state.history:
        st.divider()
        st.subheader("Recent conversation")
        for item in reversed(st.session_state.history[-5:]):
            st.markdown(f"**You:** {item['question']}")
            st.write(item["answer"])

with tab3:
    st.subheader("Adaptive MCQ practice")
    topic = st.text_input("Quiz topic", value=st.session_state.learner.current_topic, key="quiz_topic")
    count = st.slider("Number of questions", 3, 10, 5)
    if st.button("Generate quiz", type="primary", disabled=not topic.strip()):
        try:
            with st.spinner("Generating questions..."):
                st.session_state.quiz = generate_mcqs(topic, st.session_state.learner.level, count)
        except Exception as e:
            st.error(f"Quiz generation failed: {e}. Check Ollama/model availability.")
    if st.session_state.quiz:
        with st.form("quiz_form"):
            answers = []
            for i, q in enumerate(st.session_state.quiz):
                answers.append(st.radio(f"Q{i+1}. {q['question']}", q["options"], key=f"q_{i}"))
            submitted = st.form_submit_button("Submit quiz")
        if submitted:
            score = sum(a == q["answer"] for a, q in zip(answers, st.session_state.quiz))
            st.session_state.learner.update_from_quiz(score, len(st.session_state.quiz))
            st.success(f"Your score: {score}/{len(st.session_state.quiz)} ({score/len(st.session_state.quiz)*100:.1f}%)")
            for i, (a, q) in enumerate(zip(answers, st.session_state.quiz)):
                st.write(f"**Q{i+1}:** {'Correct' if a == q['answer'] else 'Incorrect'} — {q['explanation']}")
            st.info("Learner level and mastery estimate updated.")

with tab4:
    st.subheader("Learning analytics")
    learner = st.session_state.learner
    c1, c2, c3 = st.columns(3)
    c1.metric("Quiz attempts", learner.attempts)
    c2.metric("Correct answers (cumulative)", learner.correct)
    c3.metric("Mastery estimate", f"{learner.mastery:.1f}%")
    if learner.attempts:
        st.progress(min(learner.mastery / 100, 1.0))
    st.write("**Current recommendation:**", recommendation(learner))
    st.caption("Prototype note: mastery is a transparent heuristic, not a clinically or psychometrically validated score.")
