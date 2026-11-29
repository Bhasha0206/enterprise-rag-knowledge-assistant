
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from rag_pipeline import generate_answer


TEST_CASES = [
    {
        "question": "What happens when an employee leaves the company?",
        "expected_concepts": [
            "notice",
            "handover",
            "return",
            "final"
        ],
        "expect_answer": True
    },
    {
        "question": "What are the remote working rules?",
        "expected_concepts": [
            "availability",
            "confidential",
            "approved systems",
            "working environment"
        ],
        "expect_answer": True
    },
    {
        "question": "How should employees report harassment?",
        "expected_concepts": [
            "manager",
            "hr",
            "reporting"
        ],
        "expect_answer": True
    },
    {
        "question": "Explain the annual leave policy, including entitlement and approval.",
        "expected_concepts": [
            "number of leave days",
            "applicable law",
            "reasonable notice",
            "staffing"
        ],
        "expect_answer": True
    },
    {
        "question": "Who is the CEO?",
        "expected_concepts": [],
        "expect_answer": False
    }
]


def evaluate():
    passed = 0
    failed = 0
    review = 0

    print("\nENTERPRISE RAG EVALUATION")
    print("=" * 60)

    for index, test in enumerate(TEST_CASES, start=1):

        question = test["question"]

        print(f"\nTEST {index}: {question}")
        print("-" * 60)

        try:
            answer = generate_answer(question)
            print(answer)

            answer_lower = answer.lower()

            # Case-insensitive expected-term comparison.
            missing = [
                concept
                for concept in test["expected_concepts"]
                if concept.lower() not in answer_lower
            ]

            has_sources = "Sources:" in answer

            if test["expect_answer"]:
                if missing:
                    print("\nREVIEW: Missing expected terms:")
                    print(", ".join(missing))
                    review += 1

                elif not has_sources:
                    print("\nFAIL: Expected an answer with citations.")
                    failed += 1

                else:
                    print("\nPASS: Expected terms and citations found.")
                    passed += 1

            else:
                # Unsupported questions should not receive invented answers.
                refusal_phrases = [
                    "couldn't find",
                    "could not find",
                    "not specified",
                    "unable to",
                    "no information"
                ]

                refused = any(
                    phrase in answer_lower
                    for phrase in refusal_phrases
                )

                if refused:
                    print("\nPASS: Unsupported question handled safely.")
                    passed += 1
                else:
                    print("\nREVIEW: Check whether the model invented an answer.")
                    review += 1

            # Only supported-answer tests require citations.
            if test["expect_answer"] and not has_sources:
                print("WARNING: No source citations returned.")

        except Exception as error:
            print(f"\nTEST ERROR: {error}")
            failed += 1

    print("\n" + "=" * 60)
    print("FINAL EVALUATION SUMMARY")
    print("=" * 60)
    print(f"Passed:  {passed}")
    print(f"Failed:  {failed}")
    print(f"Review:  {review}")
    print(f"Total:   {len(TEST_CASES)}")

    if passed == len(TEST_CASES):
        print("\nAll evaluation checks passed.")
    else:
        print("\nSome tests need further investigation.")

    print(
        "\nNote: This is a basic keyword-based evaluation. "
        "It does not independently verify factual accuracy."
    )


if __name__ == "__main__":
    evaluate()
