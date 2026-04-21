import re
from typing import List
from config import MAX_CHUNK_SIZE

def clean_text(text: str) -> str:
    """Removes excessive whitespace, newlines, and basic boilerplate."""
    text = re.sub(r'\s+', ' ', text) # Replace multiple spaces/newlines with single space
    text = text.encode('ascii', 'ignore').decode() # Strip non-ascii encoding issues
    return text.strip()

def chunk_text(text: str, chunk_size: int = MAX_CHUNK_SIZE) -> List[str]:
    """Naively chunks text by character length, respecting word boundaries."""
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    while len(text) > chunk_size:
        # Find the last space within the chunk size to avoid cutting words
        split_idx = text.rfind(' ', 0, chunk_size)
        if split_idx == -1:
            split_idx = chunk_size
        chunks.append(text[:split_idx])
        text = text[split_idx:].strip()
    
    if text:
        chunks.append(text)
    return chunks