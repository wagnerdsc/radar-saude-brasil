"""Constrói base vetorial para RAG com ChromaDB."""
import logging
import os
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DOCS_DIR = Path(__file__).parent / "documents"
CHROMA_DIR = Path(os.getenv("CHROMA_PERSIST_DIR", Path(__file__).parent / "chroma_db"))


def build_store():
    try:
        import chromadb
        from chromadb.utils import embedding_functions
    except ImportError:
        logger.warning("ChromaDB não disponível, RAG usará modo template.")
        return

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    try:
        ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
        )
    except Exception:
        ef = embedding_functions.DefaultEmbeddingFunction()

    collection = client.get_or_create_collection(
        name="radar_saude_docs",
        embedding_function=ef,
        metadata={"hnsw:space": "cosine"},
    )

    docs = list(DOCS_DIR.glob("*.md"))
    if not docs:
        logger.warning("Nenhum documento encontrado em %s", DOCS_DIR)
        return

    ids, texts, metadatas = [], [], []
    for doc_path in docs:
        content = doc_path.read_text(encoding="utf-8")
        chunks = [c.strip() for c in content.split("\n\n") if len(c.strip()) > 50]
        for i, chunk in enumerate(chunks):
            ids.append(f"{doc_path.stem}_{i}")
            texts.append(chunk)
            metadatas.append({"source": doc_path.name, "chunk": i})

    if texts:
        collection.upsert(ids=ids, documents=texts, metadatas=metadatas)
        logger.info("Vector store: %d chunks indexados", len(texts))


if __name__ == "__main__":
    build_store()
