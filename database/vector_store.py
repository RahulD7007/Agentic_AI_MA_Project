# app/database/vector_store.py

from typing import List, Dict, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from app.config import settings
from app.models.llm_manager import llm_manager
from loguru import logger


class MedicalVectorStore:
    """Vector store for medical knowledge base and document retrieval."""

    def __init__(self):
        self.persist_directory = str(settings.DB_DIR / "chroma")
        self.embeddings = llm_manager.get_embeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        self._vectorstore = None

    @property
    def vectorstore(self) -> Chroma:
        if self._vectorstore is None:
            if self.embeddings is None:
                raise RuntimeError("Embedding model unavailable; vector search is disabled.")
            self._vectorstore = Chroma(
                collection_name=settings.CHROMA_COLLECTION,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory,
            )
        return self._vectorstore

    def add_document(self, text: str, metadata: Dict, doc_id: str = None) -> List[str]:
        """Add a medical document to the vector store."""
        chunks = self.text_splitter.split_text(text)
        documents = []

        for i, chunk in enumerate(chunks):
            doc_metadata = {
                **metadata,
                "chunk_index": i,
                "total_chunks": len(chunks),
            }
            if doc_id:
                doc_metadata["doc_id"] = doc_id
            documents.append(Document(page_content=chunk, metadata=doc_metadata))

        ids = self.vectorstore.add_documents(documents)
        logger.info(f"Added {len(documents)} chunks to vector store")
        return ids

    def search(self, query: str, k: int = 5,
               filter_dict: Optional[Dict] = None) -> List[Document]:
        """Search the medical knowledge base."""
        kwargs = {"k": k}
        if filter_dict:
            kwargs["filter"] = filter_dict

        results = self.vectorstore.similarity_search(query, **kwargs)
        return results

    def search_with_scores(self, query: str, k: int = 5) -> List[tuple]:
        """Search with relevance scores."""
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return results

    def add_medical_knowledge(self, directory: str):
        """Bulk add medical knowledge from a directory of files."""
        knowledge_dir = Path(directory)
        for file_path in knowledge_dir.rglob("*.txt"):
            try:
                text = file_path.read_text(encoding="utf-8")
                metadata = {
                    "source": str(file_path),
                    "type": "medical_knowledge",
                    "filename": file_path.name,
                }
                self.add_document(text, metadata)
                logger.info(f"Added knowledge file: {file_path.name}")
            except Exception as e:
                logger.error(f"Error adding {file_path}: {e}")


medical_vector_store = MedicalVectorStore()