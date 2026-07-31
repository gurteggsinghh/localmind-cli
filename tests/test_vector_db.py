import pytest
import os
import shutil
from unittest.mock import patch, MagicMock
from localmind.services.vector_db import LocalVectorDB

@pytest.fixture
def temp_db_dir(tmp_path):
    db_dir = tmp_path / ".localmind_test_db"
    return str(db_dir)

def test_vector_db_initialization(temp_db_dir):
    with patch("localmind.services.vector_db.chromadb.PersistentClient") as mock_client_class:
        db = LocalVectorDB(db_dir=temp_db_dir)
        assert db.db_path == os.path.expanduser(temp_db_dir)
        mock_client_class.assert_called_once()

@patch("localmind.services.vector_db.requests.post")
def test_generate_embedding_success(mock_post, temp_db_dir):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"embedding": [0.1, 0.2, 0.3]}
    mock_post.return_value = mock_response

    with patch("localmind.services.vector_db.chromadb.PersistentClient"):
        db = LocalVectorDB(db_dir=temp_db_dir)
        embedding = db._generate_embedding("test text")
        
        assert embedding == [0.1, 0.2, 0.3]
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert kwargs["json"]["model"] == "nomic-embed-text"
        assert kwargs["json"]["prompt"] == "test text"

@patch("localmind.services.vector_db.requests.post")
def test_generate_embedding_failure(mock_post, temp_db_dir):
    mock_response = MagicMock()
    mock_response.status_code = 500
    mock_post.return_value = mock_response
    mock_response.raise_for_status.side_effect = Exception("Ollama Down")

    with patch("localmind.services.vector_db.chromadb.PersistentClient"):
        db = LocalVectorDB(db_dir=temp_db_dir)
        with pytest.raises(RuntimeError, match="Failed to generate offline embedding via Ollama"):
            db._generate_embedding("test text")

def test_insert_chunks(temp_db_dir):
    mock_collection = MagicMock()
    mock_client = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection

    with patch("localmind.services.vector_db.chromadb.PersistentClient", return_value=mock_client), \
         patch.object(LocalVectorDB, "_generate_embedding", return_value=[0.1, 0.2]):
        
        db = LocalVectorDB(db_dir=temp_db_dir)
        chunks = [
            {"content": "Chunk one content", "source": "file1.txt"},
            {"content": "Chunk two content", "source": "file2.txt"}
        ]
        
        db.insert_chunks(chunks)
        
        mock_collection.add.assert_called_once()
        _, kwargs = mock_collection.add.call_args
        assert len(kwargs["ids"]) == 2
        assert len(kwargs["embeddings"]) == 2
        assert len(kwargs["documents"]) == 2
        assert len(kwargs["metadatas"]) == 2
        assert kwargs["documents"][0] == "Chunk one content"
        assert kwargs["metadatas"][0]["source"] == "file1.txt"

def test_query_context(temp_db_dir):
    mock_collection = MagicMock()
    mock_collection.query.return_value = {
        "documents": [["Retrieved Context 1", "Retrieved Context 2"]]
    }
    mock_client = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection

    with patch("localmind.services.vector_db.chromadb.PersistentClient", return_value=mock_client), \
         patch.object(LocalVectorDB, "_generate_embedding", return_value=[0.1, 0.2]):
        
        db = LocalVectorDB(db_dir=temp_db_dir)
        results = db.query_context("What is the system design?", top_k=2)
        
        assert len(results) == 2
        assert results[0] == "Retrieved Context 1"
        assert results[1] == "Retrieved Context 2"
        mock_collection.query.assert_called_once()
        _, kwargs = mock_collection.query.call_args
        assert kwargs["n_results"] == 2
        assert kwargs["query_embeddings"] == [[0.1, 0.2]]

def test_query_context_empty(temp_db_dir):
    mock_collection = MagicMock()
    mock_collection.query.return_value = {
        "documents": []
    }
    mock_client = MagicMock()
    mock_client.get_or_create_collection.return_value = mock_collection

    with patch("localmind.services.vector_db.chromadb.PersistentClient", return_value=mock_client), \
         patch.object(LocalVectorDB, "_generate_embedding", return_value=[0.1, 0.2]):
        
        db = LocalVectorDB(db_dir=temp_db_dir)
        results = db.query_context("Missing data query", top_k=4)
        
        assert results == []