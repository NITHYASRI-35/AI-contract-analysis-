from app.services.local_llm import generate_text

print("Testing local text generation model (google/flan-t5-small)...")

# 1. Test Audit Log Anomaly
prompt1 = "You are a cybersecurity auditor. Read these recent actions and output one short sentence flagging any suspicious behavior or stating that everything looks normal. Actions: upload on contract, query on contract, delete on contract, delete on contract, delete on contract\nAuditor Report:"
print("\n--- Audit Anomaly Test ---")
print(generate_text(prompt1, max_length=100))

# 2. Test Chat RAG Answer
prompt2 = "Answer the legal question based strictly on the context.\nContext: The Client shall pay a 5% commission within 30 days.\nQuestion: How much is the commission?\nAnswer:"
print("\n--- Chat RAG Test ---")
print(generate_text(prompt2, max_length=50))

# 3. Test Intent Classification
prompt3 = "Classify this legal question into one of these categories: clause_lookup, comparison, risk_assessment, entity_extraction, obligation_check, timeline_query, general.\nQuestion: What changed in version 2?\nCategory:"
print("\n--- Intent Classification Test ---")
print(generate_text(prompt3, max_length=20))
