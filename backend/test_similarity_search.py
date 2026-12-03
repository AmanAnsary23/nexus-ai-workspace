from app.services.similarity_service import search_similar_chunks


query = "How many paid leaves do employees get every year?"

results = search_similar_chunks(query, top_k=3)

print("\nUser Question:", query)
print("\nTop 3 Relevant Chunks:\n")

for index, result in enumerate(results, start=1):
    print(f"Rank: {index}")
    print(f"Similarity Score: {result['similarity_score']:.4f}")
    print(f"Page: {result['metadata'].get('page_label')}")
    print(f"Content: {result['text']}")
    print("-" * 60)