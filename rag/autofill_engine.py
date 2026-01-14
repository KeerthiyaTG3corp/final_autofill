from rag.evidence_mapper import map_questions_to_evidence
from rag.answer_generator import answer_from_evidence
from rag.exporter import export_to_excel


def run_autofill():
    print("🤖 Running AI autofill...")

    mappings = map_questions_to_evidence()
    final = []

    for m in mappings:
        if not m["evidence_found"]:
            final.append({
                "questionId": m["questionId"],
                "question": m["question"],
                "answer": "NOT FOUND",
                "evidence": ""
            })
            continue

        answer = answer_from_evidence(
            m["question"],
            m["chunk_text"],
            m["responseType"]
        )

        final.append({
            "questionId": m["questionId"],
            "question": m["question"],
            "answer": answer,
            "evidence": m["source"]
        })

    export_to_excel(final)
    print("✅ autofill.xlsx created")
    return final


if __name__ == "__main__":
    run_autofill()
