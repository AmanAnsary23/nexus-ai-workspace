
from app.services.similarity_service import search_similar_chunks
from app.services.similarity_service import tokenize_text

query = "What projects are listed in the resume?"

print("Query tokens:", tokenize_text(query))

DOCUMENT_ID = "c4fc730a-4dec-4693-942e-fb6cb159d7d5"

QUERIES = [
    "Summarize my technical skills and projects mentioned in my resume.",
    "What programming languages and frameworks are listed in the technical skills section?",
    "Describe the AI-Doc-QA project mentioned in the resume.",
    "What projects are listed in the resume?",
]


def debug_resume_retrieval():
    print("\n========== RESUME RETRIEVAL DIAGNOSTIC ==========")

    for index, query in enumerate(QUERIES, start=1):

        results = search_similar_chunks(
            query=query,
            top_k=3,
            document_ids=[DOCUMENT_ID],
            similarity_threshold=0.0
        )

        print(f"\n{'=' * 60}")
        print(f"TEST {index}")
        print(f"QUESTION: {query}")
        print(f"{'=' * 60}")

        if not results:
            print("No chunks retrieved.")
            continue

        for rank, result in enumerate(results, start=1):
            print(f"\nRank: {rank}")
            print(f"Semantic Score: {result['similarity_score']:.4f}")
            print(f"Keyword Score: {result['keyword_score']:.4f}")
            print(f"Combined Score: {result['combined_score']:.4f}")
            print(f"Document ID: {result['document_id']}")
            print(f"Chunk ID: {result['chunk_id']}")
            print(f"Content:\n{result['text']}")

    print("\n========== DIAGNOSTIC COMPLETED ==========")


if __name__ == "__main__":
    debug_resume_retrieval()
