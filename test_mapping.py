from rag.evidence_mapper import map_questions_to_evidence

results = map_questions_to_evidence()

for r in results:
    print("\n============================")
    print("Question:", r["question"])
    print("Found:", r["evidence_found"])
    print("Score:", r["score"])
    if r["evidence_found"]:
        print("Doc:", r["doc_name"])
        print("Chunk:", r["chunk_id"])
        print("Evidence:", r["chunk_text"][:300])
