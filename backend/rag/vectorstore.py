"""
Vector store management using ChromaDB.
Stores and retrieves document chunks for RAG.
"""
import os, sys
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
import os
import uuid
from typing import List
import chromadb
from chromadb.utils import embedding_functions


CHROMA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")


def get_embedding_function():
    """Use sentence-transformers for local, free embeddings."""
    return embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )


def get_chroma_client():
    return chromadb.PersistentClient(path=CHROMA_PATH)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i : i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks


class VectorStore:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.client = get_chroma_client()
        self.ef = get_embedding_function()
        self.collection = self.client.get_or_create_collection(
            name=f"session_{session_id}",
            embedding_function=self.ef,
        )

    def add_document(self, text: str, doc_type: str):
        """Chunk and add a document to the vector store."""
        chunks = chunk_text(text)
        if not chunks:
            return
        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [{"doc_type": doc_type, "chunk_index": i} for i in range(len(chunks))]
        self.collection.add(documents=chunks, ids=ids, metadatas=metadatas)

    def query(self, query_text: str, n_results: int = 5, doc_type: str = None) -> List[str]:
        """Retrieve relevant chunks for a query."""
        where = {"doc_type": doc_type} if doc_type else None
        results = self.collection.query(
            query_texts=[query_text],
            n_results=min(n_results, self.collection.count()),
            where=where,
        )
        return results["documents"][0] if results["documents"] else []

    def delete_session(self):
        """Clean up the collection after the session."""
        try:
            self.client.delete_collection(f"session_{self.session_id}")
        except Exception:
            pass
