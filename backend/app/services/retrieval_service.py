# from app.integrations.embedding_model import get_embedding_model
# from app.services.similarity_service import search_similar_chunks
# from app.services.context_service import build_context

# def generate_query_embedding(query: str):
#     model = get_embedding_model()

#     query_embedding = model.embed_query(query)

#     return query_embedding


# def retrieve_context(query: str, top_k: int = 3):
#     retrieved_chunks = search_similar_chunks(query, top_k)

#     context = build_context(retrieved_chunks)

#     return {
#         "question": query,
#         "context": context,
#         "sources": [
#             chunk["metadata"].get("page_label", "Unknown")
#             for chunk in retrieved_chunks
#         ]
#     }

from app.integrations.embedding_model import get_embedding_model


def generate_query_embedding(query: str):
    model = get_embedding_model()

    query_embedding = model.embed_query(query)

    return query_embedding