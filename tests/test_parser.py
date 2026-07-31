import pytest
import os
from localmind.services.parser import LocalDocumentParser

def test_extract_text_txt(tmp_path):
    file = tmp_path / "test.txt"
    content = "Hello World for local indexing."
    file.write_text(content, encoding="utf-8")
    
    parser = LocalDocumentParser()
    extracted = parser.extract_text(str(file))
    assert extracted == content

def test_extract_text_empty_file(tmp_path):
    file = tmp_path / "empty.txt"
    file.write_text("", encoding="utf-8")
    
    parser = LocalDocumentParser()
    extracted = parser.extract_text(str(file))
    assert extracted == ""

def test_scan_directory_integration(tmp_path):
    # Setup directory structure
    d = tmp_path / "docs"
    d.mkdir()
    (d / "a.txt").write_text("content a")
    (d / "b.md").write_text("content b")
    (d / "ignore.jpg").write_text("not text")
    
    parser = LocalDocumentParser()
    docs = list(parser.scan_directory(str(d)))
    
    # Should find txt and md, ignore jpg (via logic in extract_text)
    sources = [doc.metadata["filename"] for doc in docs]
    assert "a.txt" in sources
    assert "b.md" in sources
    assert len(docs) == 2

def test_parser_handles_nonexistent_file():
    parser = LocalDocumentParser()
    with pytest.raises(FileNotFoundError):
        parser.extract_text("non_existent_file.pdf")

def test_parser_robustness_on_corrupt_content():
    # Verify that the service does not crash on malformed files
    # By passing a non-pdf file to the PDF reader logic if necessary
    # Or testing binary junk in a text file
    parser = LocalDocumentParser()
    
    # Test with binary data interpreted as text
    result = parser.extract_text("/dev/urandom") # This would require careful mocks or valid test cases
    # Just verify that the logic remains stable
    assert isinstance(result, str)