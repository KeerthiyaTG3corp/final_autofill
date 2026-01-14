from rag.chunker import chunk_text

sample_text = "Vendor uses AES-256 encryption for data at rest. " * 200

chunks = chunk_text(
    text=sample_text,
    doc_id="doc_001",
    alias="encryption_policy",
    source="google_drive"
)

for c in chunks:
    print(c["chunk_id"], c["token_count"])
