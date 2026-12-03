
from evaluations.test_dataset import TEST_CASES
from app.services.similarity_service import search_similar_chunks


def evaluate_retrieval():
    positive_tests = [
        case for case in TEST_CASES
        if case["expected_document_id"] is not None
    ]

    negative_tests = [
        case for case in TEST_CASES
        if case["expected_document_id"] is None
    ]

    hit_count = 0
    precision_scores = []

    print("\n========== POSITIVE TESTS ==========")

    for index, case in enumerate(positive_tests, start=1):
        results = search_similar_chunks(
            query=case["question"],
            top_k=3
        )

        expected_ids = set(case["expected_chunk_ids"])
        retrieved_ids = {
            result["chunk_id"] for result in results
        }

        expected_document_id = case["expected_document_id"]

        hit = any(
            result["document_id"] == expected_document_id
            for result in results
        )

        relevant_retrieved = retrieved_ids.intersection(expected_ids)

        precision = (
            len(relevant_retrieved) / len(results)
            if results else 0
        )

        if hit:
            hit_count += 1

        precision_scores.append(precision)

        print(f"\nTest {index}: {'PASS' if hit else 'FAIL'}")
        print(f"Question: {case['question']}")
        print(f"Retrieved chunks: {len(results)}")
        print(f"Relevant chunks: {len(relevant_retrieved)}")
        print(f"Precision@3: {precision:.2f}")

    negative_passed = 0

    print("\n========== NEGATIVE TESTS ==========")

    for index, case in enumerate(negative_tests, start=1):
        results = search_similar_chunks(
            query=case["question"],
            top_k=3
        )

        passed = len(results) == 0

        if passed:
            negative_passed += 1

        print(f"\nTest {index}: {'PASS' if passed else 'FAIL'}")
        print(f"Question: {case['question']}")
        print(f"Retrieved chunks: {len(results)}")

    hit_rate = (
        hit_count / len(positive_tests) * 100
        if positive_tests else 0
    )

    average_precision = (
        sum(precision_scores) / len(precision_scores) * 100
        if precision_scores else 0
    )

    rejection_rate = (
        negative_passed / len(negative_tests) * 100
        if negative_tests else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Positive tests: {hit_count}/{len(positive_tests)}")
    print(f"Hit@3: {hit_rate:.2f}%")
    print(f"Average Precision@3: {average_precision:.2f}%")
    print(f"Negative rejection: {negative_passed}/{len(negative_tests)}")
    print(f"Negative rejection rate: {rejection_rate:.2f}%")


if __name__ == "__main__":
    evaluate_retrieval()
