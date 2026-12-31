from pathlib import Path
from typing import List
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from src.config import EMBEDDING_MODEL, CHROMA_DIR

def get_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

def load_file(path: str):
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return PyPDFLoader(path).load()
    if suffix in {".txt", ".md"}:
        return TextLoader(path, encoding="utf-8").load()
    raise ValueError("Supported formats: PDF, TXT and MD")

def index_files(paths: List[str]):
    docs = []
    for path in paths:
        docs.extend(load_file(path))
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
    chunks = splitter.split_documents(docs)
    if not chunks:
        raise ValueError("No readable text was found in the uploaded files.")
    db = Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        persist_directory=CHROMA_DIR,
        collection_name="course_material"
    )
    return len(chunks), db

def get_vectorstore():
    return Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=get_embeddings(),
        collection_name="course_material"
    )
