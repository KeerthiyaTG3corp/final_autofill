import pandas as pd

def export_to_excel(rows):
    df = pd.DataFrame([{
        "questionId": r["questionId"],
        "question": r["question"],
        "answer": r["answer"],
        "evidence": r["evidence"]
    } for r in rows])

    df.to_excel("autofill.xlsx", index=False)
    print("📄 autofill.xlsx created")
