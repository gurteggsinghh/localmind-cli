import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any
import requests

class LocalVectorDB:
    """Manages the lifecycle of the local embedded ChromaDB database."""
    
    def __init__(self, db_dir: str = "~/.localmind/db"):
        self.db_path = os.path.expanduser(db_dir)
        os.makedirs(self.db_path, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=self.db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection("local_kb")

    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embeddings offline using the local Ollama daemon."""
        url = "http://localhost:11434/api/embeddings"
        payload = {"model": "nomic-embed-text", "prompt": text}
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()["embedding"]
        except Exception as e:
            raise RuntimeError(f"Failed to generate offline embedding via Ollama: {e}")

    def insert_chunks(self, chunks: List[Dict[str, Any]]):
        ids = []
        embeddings = []
        documents = []
        metadatas = []
        
        for idx, chunk in enumerate(chunks):
            chunk_id = f"{chunk['source']}_{idx}"
            embedding = self._generate_embedding(chunk["content"])
            
            ids.append(chunk_id)
            embeddings.append(embedding)
            documents.append(chunk["content"])
            metadatas.append({"source": chunk["source"]})
            
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    def query_context(self, prompt: str, top_k: int = 4) -> List[str]:
        """Perform semantic search and return the most relevant context chunks."""
        query_vector = self._generate_embedding(prompt)
        results = self.collection.query(
            query_embeddings=[query_vector],
            n_results=top_k
        )
        return results["documents"][0] if results["documents"] else []