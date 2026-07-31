import os
from typing import Generator
import pypdf
import docx2txt
from localmind.core.schema import Document

class LocalDocumentParser:
    """Zero-network local file parser supporting PDFs, Word Docs, and Markdown."""
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext in [".txt", ".md"]:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        elif ext == ".pdf":
            text = []
            with open(file_path, "rb") as f:
                reader = pypdf.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
            return "\n".join(text)
        elif ext == ".docx":
            return docx2txt.process(file_path)
        return ""

    def scan_directory(self, path: str) -> Generator[Document, None, None]:
        expanded_path = os.path.expanduser(path)
        if not os.path.exists(expanded_path):
            return
            
        for root, _, files in os.walk(expanded_path):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    text = self.extract_text(file_path)
                    if text and text.strip():
                        yield Document(
                            content=text,
                            metadata={"source": file_path, "filename": file}
                        )
                except Exception:
                    # Robust local failure handling: skip corrupt files silently
                    continue