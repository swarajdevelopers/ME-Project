from langchain_community.llms import Ollama
from langchain_core.prompts import ChatPromptTemplate
from src.config import OLLAMA_MODEL, OLLAMA_BASE_URL
from src.knowledge_base import get_vectorstore

SYSTEM = """You are an evidence-grounded AI tutor for Computer Engineering students.
Use the retrieved course material as the primary source. Explain in clear, beginner-friendly
language, define technical terms, and use a small example where useful. If the material
does not contain the answer, say so clearly and distinguish general knowledge from source
content. Never invent citations, page numbers, or facts. End with one short check-for-understanding question."""

def answer_question(question: str, learner_level: str = "Beginner", topic: str = ""):
    db = get_vectorstore()
    docs = db.similarity_search(question, k=4)
    context = "\n\n".join(
        f"[Source: {d.metadata.get('source','uploaded material')}, page: {d.metadata.get('page','N/A')}]\n{d.page_content}"
        for d in docs
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM),
        ("human", "Learner level: {level}\nCurrent topic: {topic}\n\nRetrieved context:\n{context}\n\nQuestion: {question}\n\nAnswer:")
    ])
    llm = Ollama(model=OLLAMA_MODEL, base_url=OLLAMA_BASE_URL, temperature=0.2)
    chain = prompt | llm
    result = chain.invoke({
        "level": learner_level, "topic": topic or "Not specified",
        "context": context or "No matching course material was retrieved.",
        "question": question
    })
    sources = []
    for d in docs:
        item = {"source": d.metadata.get("source", "Uploaded file"),
                "page": d.metadata.get("page", "N/A")}
        if item not in sources:
            sources.append(item)
    return result, sources
