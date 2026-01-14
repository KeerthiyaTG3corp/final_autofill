from rag.drive_sync import list_drive_files, sync_drive
from rag.extract import extract_text
from rag.chunker import chunk_text
from rag.embed_store import embed_chunks, load, save
import faiss
import numpy as np


def _remove_old_chunks(file_id):
    index, meta = load()
    if index is None:
        return

    keep_meta = []
    keep_vectors = []

    for i, m in enumerate(meta):
        if m["doc_id"] != file_id:
            keep_meta.append(m)
            keep_vectors.append(index.reconstruct(i))

    # If nothing removed, just return
    if len(keep_meta) == len(meta):
        return

    # Rebuild FAISS index
    if keep_vectors:
        vectors = np.array(keep_vectors).astype("float32")
        dim = vectors.shape[1]
        new_index = faiss.IndexFlatIP(dim)
        new_index.add(vectors)
    else:
        new_index = None

    save(new_index, keep_meta)


def run_incremental_update():
    print("🔄 Scanning Google Drive evidence folder...")

    files = list_drive_files()

    transcripts = {}
    meta = {}

    for f in files:
        try:
            text = extract_text(f["id"], f["mimeType"])
            transcripts[f["id"]] = text
            meta[f["id"]] = f
        except Exception as e:
            print(f"⚠️ Failed to read {f['name']}: {e}")

    sync = sync_drive(transcripts)
    changed = sync["new"] + sync["updated"]

    print(f"📄 New files: {len(sync['new'])}, Updated files: {len(sync['updated'])}")

    total = 0

    for fid in changed:
        f = meta[fid]

        # Remove old chunks for this file (important!)
        _remove_old_chunks(fid)

        chunks = chunk_text(
            transcripts[fid],
            doc_id=fid,
            alias=f["name"],
            source="google_drive"
        )

        added = embed_chunks(chunks)
        total += added

        print(f"➕ {f['name']} → {added} chunks indexed")

    print(f"\n✅ Indexed {total} new chunks")


if __name__ == "__main__":
    run_incremental_update()
