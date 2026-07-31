import requests
import json
from typing import Generator, Dict, Any

class LocalLLMService:
    """Manages the generation configuration and streaming interactions with Ollama."""
    
    def __init__(self, model_name: str = "deepseek-r1:8b"):
        self.url = "http://localhost:11434/api/generate"
        self.model_name = model_name

    def stream_inference(self, prompt: str, system_prompt: str) -> Generator[str, None, None]:
        """Streams output chunks in real-time from the local SLM."""
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "system": system_prompt,
            "options": {
                "temperature": 0.2,   # Set low temperature for factual RAG accuracy
                "top_p": 0.9,
                "num_ctx": 8192        # Expand context window for large chunks
            },
            "stream": True
        }
        
        try:
            response = requests.post(self.url, json=payload, stream=True, timeout=30)
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    data = json.loads(decoded)
                    yield data.get("response", "")
        except Exception as e:
            raise RuntimeError(f"Ollama inference connection failure: {e}")