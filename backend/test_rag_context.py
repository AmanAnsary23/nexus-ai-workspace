from app.services.rag_service import prepare_rag_context


query = "How many paid leaves do employees get every year?"

result = prepare_rag_context(query, top_k=3)

print("\nQuestion:")
print(result["question"])

print("\nRetrieved Context:")
print(result["context"])

print("\nSources:")
for source in result["sources"]:
    print(source)