from rag.questionnaire import load_questions
from rag.embed_store import search
from rag.evidence_loader import load_url_file

TOP_K = 5
LOW_THRESHOLD = 0.30


def map_questions_to_evidence():
    questions = load_questions()
    mappings = []

    for q in questions:
        qid = q["questionId"]
        question = q["questionLabel"]
        response_type = q["responseType"]

        # 1️⃣ Direct evidence URL always wins
        if q.get("evidence_url"):
            text = load_url_file(q["evidence_url"])
            mappings.append({
                "questionId": qid,
                "question": question,
                "responseType": response_type,
                "chunk_text": text,
                "evidence_found": True,
                "source": q["evidence_url"]
            })
            continue

        # 2️⃣ FAISS search
        results = search(question, top_k=TOP_K)

        if not results or results[0]["score"] < LOW_THRESHOLD:
            mappings.append({
                "questionId": qid,
                "question": question,
                "responseType": response_type,
                "evidence_found": False
            })
            continue

        # Use only the best match (highest similarity)
        best = results[0]

        mappings.append({
            "questionId": qid,
            "question": question,
            "responseType": response_type,
            "chunk_text": best["meta"]["text"],
            "evidence_found": True,
            "source": best["meta"]["alias"]
        })

    return mappings
