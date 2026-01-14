import hashlib
from typing import List, Dict
import tiktoken

# Tokenizer (accurate for GPT / LLaMA style token counts)
tokenizer = tiktoken.get_encoding("cl100k_base")

CHUNK_SIZE = 400      # tokens (within 300–500)
CHUNK_OVERLAP = 50    # tokens (within 30–50)


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chunk_text(
    text: str,
    doc_id: str,
    alias: str,
    source: str
) -> List[Dict]:
    """
    Split document text into overlapping token-aware chunks.
    """

    tokens = tokenizer.encode(text)
    chunks = []

    start = 0
    chunk_idx = 0

    while start < len(tokens):
        end = start + CHUNK_SIZE
        chunk_tokens = tokens[start:end]
        chunk_text = tokenizer.decode(chunk_tokens)

        # Normalize whitespace for stable hashing
        normalized = " ".join(chunk_text.split())

        chunks.append({
            "doc_id": doc_id,
            "alias": alias,
            "chunk_id": f"{doc_id}_chunk_{chunk_idx}",
            "page": None,
            "paragraph": None,
            "source": source,
            "text": chunk_text,
            "token_count": len(chunk_tokens),
            "hash": _hash_text(normalized)
        })

        chunk_idx += 1
        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks
