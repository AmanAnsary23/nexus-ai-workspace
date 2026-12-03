
import logging

from app.services.similarity_service import search_similar_chunks
from app.services.context_service import build_context
from app.services.llm_service import generate_answer, rewrite_query

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def prepare_rag_context(
    query: str,
    top_k: int = 3,
    document_ids: list[str] | None = None,
    conversation_history: list | None = None
):
    # Rewrite the query using conversation history
    rewritten_query = rewrite_query(
        query,
        conversation_history
    )

    print("DEBUG: prepare_rag_context executed")
    print("DEBUG: Original query:", query)
    print("DEBUG: Rewritten query:", rewritten_query)

    logger.info("Original query: %s", query)
    logger.info("Rewritten retrieval query: %s", rewritten_query)

    # Retrieve chunks using the rewritten query
    retrieved_chunks = search_similar_chunks(
        rewritten_query,
        top_k,
        document_ids
    )

    context = build_context(retrieved_chunks)

    sources = [
        {
            "filename": chunk["metadata"].get(
                "filename",
                chunk["metadata"].get("source", "Unknown")
            ),
            "page": chunk["metadata"].get("page_label", "Unknown"),
            "chunk_id": chunk["chunk_id"]
        }
        for chunk in retrieved_chunks
    ]

    return {
        "question": query,
        "rewritten_query": rewritten_query,
        "context": context,
        "sources": sources
    }


def ask_question(
    query: str,
    top_k: int = 3,
    document_ids: list[str] | None = None,
    conversation_history: list | None = None
):
    rag_data = prepare_rag_context(
        query,
        top_k,
        document_ids,
        conversation_history
    )

    # Generate answer using the original question
    answer = generate_answer(
        question=rag_data["question"],
        context=rag_data["context"],
        conversation_history=conversation_history
    )

    return {
        "question": query,
        "answer": answer,
        "sources": rag_data["sources"]
    }
