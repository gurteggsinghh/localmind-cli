from localmind.services.vector_db import LocalVectorDB
from localmind.services.llm import LocalLLMService
from typing import Generator

class RAGOrchestrationEngine:
    """Combines semantic search and local model execution for private RAG responses."""
    
    def __init__(self, model_name: str = "deepseek-r1:8b"):
        self.db = LocalVectorDB()
        self.llm = LocalLLMService(model_name=model_name)

    def execute_rag_pipeline(self, query: str) -> Generator[str, None, None]:
        # Step 1: Retrieve context
        context_chunks = self.db.query_context(query, top_k=4)
        context_block = "\n---\n".join(context_chunks)
        
        # Step 2: Build the system prompt
        system_instructions = (
            "You are LocalMind, a secure offline AI assistant. "
            "You are provided with highly sensitive context from the user's private documents below. "
            "Your task is to answer the query factual-only using ONLY this context. "
            "If the answer cannot be found in the context, say 'I cannot find that in my offline index.'\n\n"
            f"--- CONTEXT START ---\n{context_block}\n--- CONTEXT END ---"
        )
        
        # Step 3: Call Ollama to stream the answer
        return self.llm.stream_inference(prompt=query, system_prompt=system_instructions)