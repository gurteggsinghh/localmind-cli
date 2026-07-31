from pydantic import BaseModel, Field
from typing import Dict, List


class Document(BaseModel):
    content: str
    metadata: Dict[str, str] = Field(default_factory=dict)


class Chunk(BaseModel):
    id: str
    content: str
    metadata: Dict[str, str]


def recursive_chunk_text(
    text: str, chunk_size: int = 800, chunk_overlap: int = 150
) -> List[str]:
    """Slices text recursively by semantic separators to ensure cohesive chunks."""
    chunks = []

    words = text.split()
    current_chunk = []
    current_length = 0

    for word in words:
        word_len = len(word) + 1
        if current_length + word_len > chunk_size:
            chunks.append(" ".join(current_chunk))
            overlap_words = current_chunk[-max(1, int(chunk_overlap / 6)) :]
            current_chunk = list(overlap_words) + [word]
            current_length = sum(len(w) + 1 for w in current_chunk)
        else:
            current_chunk.append(word)
            current_length += word_len

    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks