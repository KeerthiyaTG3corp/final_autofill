from rag.llm_agent import gpt_answer


def answer_from_evidence(question, evidence_text, response_type):
    if not evidence_text or not evidence_text.strip():
        return "NOT FOUND"

    answer, _ = gpt_answer(question, evidence_text, response_type)
    return answer.strip()
