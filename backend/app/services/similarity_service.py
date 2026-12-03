# import numpy as np
# import json

# from app.repositories.vector_repository import get_all_document_chunks
# from app.services.retrieval_service import generate_query_embedding

# def calculate_cosine_similarity(query_embedding, document_embedding):
#     query_vector = np.array(query_embedding)
#     document_vector = np.array(document_embedding)

#     similarity = np.dot(query_vector, document_vector) / (
#         np.linalg.norm(query_vector) * np.linalg.norm(document_vector)
#     )

#     return float(similarity)

# def search_similar_chunks(
#     query: str,
#     top_k: int = 3,
#     document_ids: list[str] | None = None,
#     similarity_threshold: float = 0.50
# ):
#     query_embedding = generate_query_embedding(query)

#     records = get_all_document_chunks(document_ids)

#     results = []

#     for record in records:
#         chunk_id, chunk_text, embedding_json, metadata_json, document_id = record

#         document_embedding = json.loads(embedding_json)

#         similarity_score = calculate_cosine_similarity(
#             query_embedding,
#             document_embedding
#         )

#         results.append({
#             "chunk_id": chunk_id,
#             "document_id": document_id,
#             "text": chunk_text,
#             "metadata": json.loads(metadata_json),
#             "similarity_score": similarity_score
#         })

#     results = [
#         item for item in results
#         if item["similarity_score"] >= similarity_threshold
#     ]

#     results.sort(
#         key=lambda item: item["similarity_score"],
#         reverse=True
#     )

#     return results[:top_k]


import numpy as np
import json
import re

from app.repositories.vector_repository import get_all_document_chunks
from app.services.retrieval_service import generate_query_embedding


STOP_WORDS = {
    "what", "is", "are", "the", "a", "an", "my",
    "me", "i", "in", "on", "of", "to", "and",
    "or", "for", "from", "with", "how", "has",
    "have", "mentioned", "describe", "summarize"
}


def tokenize_text(text: str) -> set[str]:
    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    return {
        word
        for word in words
        if len(word) > 2 and word not in STOP_WORDS
    }


def calculate_cosine_similarity(query_embedding, document_embedding):
    query_vector = np.array(query_embedding)
    document_vector = np.array(document_embedding)

    similarity = np.dot(query_vector, document_vector) / (
        np.linalg.norm(query_vector) * np.linalg.norm(document_vector)
    )

    return float(similarity)


def calculate_keyword_score(query: str, chunk_text: str) -> float:
    query_keywords = tokenize_text(query)
    chunk_keywords = tokenize_text(chunk_text)

    if not query_keywords:
        return 0.0

    matched_keywords = query_keywords.intersection(chunk_keywords)

    return len(matched_keywords) / len(query_keywords)


def search_similar_chunks(
    query: str,
    top_k: int = 3,
    document_ids: list[str] | None = None,
    similarity_threshold: float = 0.0
):
    query_embedding = generate_query_embedding(query)

    records = get_all_document_chunks(document_ids)

    results = []

    for record in records:
        chunk_id, chunk_text, embedding_json, metadata_json, document_id = record

        document_embedding = json.loads(embedding_json)

        semantic_score = calculate_cosine_similarity(
            query_embedding,
            document_embedding
        )

        keyword_score = calculate_keyword_score(
            query,
            chunk_text
        )

        combined_score = (
            0.7 * semantic_score +
            0.3 * keyword_score
        )

        results.append({
            "chunk_id": chunk_id,
            "document_id": document_id,
            "text": chunk_text,
            "metadata": json.loads(metadata_json),
            "similarity_score": semantic_score,
            "keyword_score": keyword_score,
            "combined_score": combined_score
        })

    results = [
        item for item in results
        if item["combined_score"] >= similarity_threshold
    ]

    results.sort(
        key=lambda item: item["combined_score"],
        reverse=True
    )

    return results[:top_k]
