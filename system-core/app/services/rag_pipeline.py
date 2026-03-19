import chromadb
from typing import List
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document


class RAGPipeline:
    def __init__(self):
        # Initialize an Ollama embedder using the local model
        self.embeddings = OllamaEmbeddings(
            model="llama3.2", base_url="http://localhost:11434"
        )
        # Use an in-memory/persistent ChromaDB client locally
        self.client = chromadb.PersistentClient(path="./chroma_data")

        # We will store verified knowledge in 'library_of_alexandria'
        # collection
        self.collection = self.client.get_or_create_collection(
            name="library_of_alexandria", metadata={"hnsw:space": "cosine"}
        )

    def seed_knowledge_base(self, documents: List[Document]):
        """
        Ingests high-quality coding documentation, textbooks, and best practices.
        """
        texts = [doc.page_content for doc in documents]
        metadatas = [doc.metadata for doc in documents]
        ids = [f"doc_{i}" for i in range(len(documents))]

        # Embeddings to turn texts into vectors
        embedded_texts = self.embeddings.embed_documents(texts)
        self.collection.add(
            embeddings=embedded_texts,
            documents=texts,
            metadatas=metadatas,
            ids=ids,
        )

    def retrieve_context(self, query: str, n_results: int = 3) -> str:
        """
        Retrieves relevant contexts from the library based on the user's query.
        """
        query_embedding = self.embeddings.embed_query(query)

        results = self.collection.query(
            query_embeddings=[query_embedding], n_results=n_results
        )

        # Combine retrieved documents into a single context string
        if results["documents"] and len(results["documents"]) > 0:
            contexts = results["documents"][0]
            return "\n\n---\n\n".join(contexts)

        return (
            "No relevant verified knowledge found "
            "in the Library of Alexandria."
        )


rag_service = RAGPipeline()
