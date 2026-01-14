from embed_store import embed_chunks, search

dummy_chunks = [
    {
        "doc_id": "doc1",
        "alias": "policy",
        "chunk_id": "doc1_chunk_0",
        "source": "google_drive",
        "text": "Vendor uses AES-256 encryption for data at rest.",
        "hash": "h1"
    },
    {
        "doc_id": "doc1",
        "alias": "policy",
        "chunk_id": "doc1_chunk_1",
        "source": "google_drive",
        "text": "All data in transit is protected using TLS 1.2.",
        "hash": "h2"
    }
]

added = embed_chunks(dummy_chunks)
print("New chunks embedded:", added)

results = search("How is data encrypted?")
for r in results:
    print(r["score"], r["meta"]["text"])
