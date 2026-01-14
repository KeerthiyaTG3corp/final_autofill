from rag.questionnaire import load_questions

qs = load_questions()

for q in qs[:5]:
    print(q)
