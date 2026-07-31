import pytest
import os
import shutil
from unittest.mock import MagicMock, patch
from localmind.core.engine import RAGOrchestrationEngine
from localmind.core.schema import recursive_chunk_text

def test_recursive_chunk_text_boundaries():
    sample_text = "localmind " * 200
    chunk_size = 100
    chunk_overlap = 20
    chunks = recursive_chunk_text(sample_text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    
    assert len(chunks) > 1
    assert all(len(c) <= (chunk_size + 20) for c in chunks)

@patch("localmind.services.vector_db.LocalVectorDB")
@patch("localmind.services.llm.LocalLLMService")
def test_rag_pipeline_execution(mock_llm, mock_db):
    mock_db_instance = mock_db.return_value
    mock_db_instance.query_context.return_value = ["context chunk 1", "context chunk 2"]
    
    mock_llm_instance = mock_llm.return_value
    mock_llm_instance.stream_inference.return_value = iter(["partial", " response"])
    
    engine = RAGOrchestrationEngine(model_name="test-model")
    result = list(engine.execute_rag_pipeline("test query"))
    
    assert result == ["partial", " response"]
    mock_db_instance.query_context.assert_called_once_with("test query", top_k=4)
    mock_llm_instance.stream_inference.assert_called_once()

def test_engine_initialization_persistence(tmp_path):
    d = tmp_path / ".localmind"
    d.mkdir()
    
    with patch("chromadb.PersistentClient") as mock_client:
        engine = RAGOrchestrationEngine()
        assert engine.db is not None
        mock_client.assert_called()

def test_invalid_query_handling():
    with patch("localmind.services.vector_db.LocalVectorDB") as mock_db:
        mock_db.return_value.query_context.return_value = []
        engine = RAGOrchestrationEngine()
        
        with patch("localmind.services.llm.LocalLLMService.stream_inference") as mock_stream:
            mock_stream.return_value = iter(["I cannot find that in my offline index."])
            result = list(engine.execute_rag_pipeline("unindexed query"))
            assert "cannot find" in result[0].lower()