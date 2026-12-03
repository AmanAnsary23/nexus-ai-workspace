from app.services.rag_service import ask_question


query = "How many paid leaves do employees get every year?"

result = ask_question(query)

print("\nQuestion:")
print(result["question"])

print("\nNexus AI Answer:")
print(result["answer"])

print("\nSources:")
for source in result["sources"]:
    print(f"Page: {source['page']} | Chunk ID: {source['chunk_id']}")