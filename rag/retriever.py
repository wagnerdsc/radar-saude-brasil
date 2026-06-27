"""Retriever para documentos oficiais."""
import os
from pathlib import Path


def retrieve(query: str, n_results: int = 3) -> list[dict]:
    chroma_dir = Path(os.getenv("CHROMA_PERSIST_DIR", Path(__file__).parent / "chroma_db"))
    if not chroma_dir.exists():
        return _fallback_docs(query)

    try:
        import chromadb
        from chromadb.utils import embedding_functions

        client = chromadb.PersistentClient(path=str(chroma_dir))
        try:
            ef = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
            )
        except Exception:
            ef = embedding_functions.DefaultEmbeddingFunction()

        collection = client.get_collection("radar_saude_docs", embedding_function=ef)
        results = collection.query(query_texts=[query], n_results=n_results)
        docs = []
        for i, doc in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i] if results["metadatas"] else {}
            docs.append({"text": doc, "source": meta.get("source", "documento")})
        return docs
    except Exception:
        return _fallback_docs(query)


def _fallback_docs(query: str) -> list[dict]:
    docs_dir = Path(__file__).parent / "documents"
    results = []
    q = query.lower()
    for doc_path in docs_dir.glob("*.md"):
        content = doc_path.read_text(encoding="utf-8")
        for para in content.split("\n\n"):
            if any(word in para.lower() for word in q.split() if len(word) > 3):
                results.append({"text": para.strip(), "source": doc_path.name})
    return results[:3]
