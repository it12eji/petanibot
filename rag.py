"""RAG helpers: build vector store dari dokumen dan retriever untuk agent."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

CHROMA_DIR = os.getenv("CHROMA_DIR", "./chroma_db")
DOCS_DIR = os.getenv("DOCS_DIR", "./docs")
COLLECTION_NAME = "panduan_pertanian"

EMBEDDING_MODEL = "models/gemini-embedding-001"


def _embeddings() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)


def _load_documents(docs_dir: str):
    docs = []
    base = Path(docs_dir)
    if not base.exists():
        return docs
    for path in base.rglob("*"):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        try:
            if suffix == ".pdf":
                docs.extend(PyPDFLoader(str(path)).load())
            elif suffix == ".md":
                try:
                    docs.extend(UnstructuredMarkdownLoader(str(path)).load())
                except Exception:
                    docs.extend(TextLoader(str(path), encoding="utf-8").load())
            elif suffix in {".txt"}:
                docs.extend(TextLoader(str(path), encoding="utf-8").load())
        except Exception as e:
            print(f"[skip] {path.name}: {e}")
    return docs


def build_vectorstore(rebuild: bool = False) -> Chroma:
    """Build atau load Chroma vector store. Set rebuild=True untuk re-index."""
    if rebuild and Path(CHROMA_DIR).exists():
        import shutil
        shutil.rmtree(CHROMA_DIR)

    if Path(CHROMA_DIR).exists() and any(Path(CHROMA_DIR).iterdir()):
        return Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=_embeddings(),
            persist_directory=CHROMA_DIR,
        )

    documents = _load_documents(DOCS_DIR)
    if not documents:
        raise RuntimeError(
            f"Tidak ada dokumen di {DOCS_DIR}. "
            "Tambahkan file PDF/Markdown ke folder docs/ lalu jalankan ulang."
        )

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(documents)

    vs = Chroma.from_documents(
        documents=chunks,
        embedding=_embeddings(),
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
    )
    return vs


def get_retriever(k: int = 4):
    vs = build_vectorstore(rebuild=False)
    return vs.as_retriever(search_kwargs={"k": k})
