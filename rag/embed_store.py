import os, json, faiss, numpy as np
from openai import OpenAI

client = OpenAI()
EMBED_MODEL = "text-embedding-3-large"
INDEX_PATH = "faiss.index"
META_PATH = "faiss_meta.json"


def _normalize(vectors: np.ndarray):
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / norms


def load():
    if os.path.exists(INDEX_PATH):
        index = faiss.read_index(INDEX_PATH)
        meta = json.load(open(META_PATH, "r"))
    else:
        index = None
        meta = []
    return index, meta


def save(index, meta):
    faiss.write_index(index, INDEX_PATH)
    json.dump(meta, open(META_PATH, "w"), indent=2)


def embed_chunks(chunks):
    index, meta = load()
    existing_hashes = {m["hash"] for m in meta}

    new_chunks = [c for c in chunks if c["hash"] not in existing_hashes]
    if not new_chunks:
        return 0

    texts = [c["text"] for c in new_chunks]
    embeddings = client.embeddings.create(model=EMBED_MODEL, input=texts)

    vectors = np.array([e.embedding for e in embeddings.data]).astype("float32")
    vectors = _normalize(vectors)

    if index is None:
        index = faiss.IndexFlatIP(vectors.shape[1])

    index.add(vectors)

    for c in new_chunks:
        meta.append(c)

    save(index, meta)
    return len(new_chunks)


def search(query, top_k=5):
    index, meta = load()
    if index is None:
        return []

    qvec = client.embeddings.create(model=EMBED_MODEL, input=[query]).data[0].embedding
    vec = np.array([qvec]).astype("float32")
    vec = _normalize(vec)

    scores, ids = index.search(vec, top_k)

    results = []
    for i, s in zip(ids[0], scores[0]):
        if i == -1:
            continue
        results.append({
            "score": float(s),
            "meta": meta[i]
        })

    return results
