from rag.autofill_engine import run_autofill

rows = run_autofill()

for r in rows:
    print("\n======================")
    print("Q:", r["question"])
    print("Doc:", r.get("doc_name"))
    print("Answer:", r["answer"])
