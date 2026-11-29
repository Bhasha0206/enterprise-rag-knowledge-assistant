
import sqlite3
import json
import math
import re

from embedding_store import generate_embedding, DB_PATH


def tokenize(text: str) -> set[str]:
    """Convert text into normalized searchable terms."""

    words = re.findall(r"\b[a-z]{3,}\b", text.lower())

    normalized = set()

    for word in words:
        # Basic normalization for common English word variations.
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word.endswith("ing") and len(word) > 5:
            word = word[:-3]
        elif word.endswith("ed") and len(word) > 4:
            word = word[:-2]
        elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
            word = word[:-1]

        normalized.add(word)

    return normalized


def expand_query(question: str) -> str:
    """Expand company-policy questions with relevant terminology."""

    normalized = question.lower()
    expansions = []

    if any(term in normalized for term in [
        "leaves the company",
        "leave the company",
        "leaving the company",
        "employee departure",
        "employee exit",
        "employee exits",
        "resignation"
    ]):
        expansions.append(
            "separation resignation termination notice period "
            "formal notice handover return company property assets "
            "devices final wages accrued leave expenses benefits "
            "post-employment continuing obligations"
        )

    if any(term in normalized for term in [
        "remote",
        "work from home",
        "hybrid"
    ]):
        expansions.append(
            "remote work working from home hybrid work "
            "role suitability manager approval security "
            "local rules availability confidential information "
            "approved systems suitable working environment"
        )

    if any(term in normalized for term in [
        "harassment",
        "bullying",
        "discrimination"
    ]):
        expansions.append(
            "harassment bullying discrimination reporting "
            "concerns manager HR safeguarding confidential "
            "reporting channel bypass manager"
        )

    if any(term in normalized for term in [
        "annual leave",
        "vacation",
        "leave entitlement"
    ]):
        expansions.append(
            "annual leave vacation entitlement accrual "
            "carry over approval leave request reasonable notice "
            "contract applicable law staffing operational needs"
        )

    return question + " " + " ".join(expansions)


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float]
) -> float:
    """Calculate cosine similarity between two vectors."""

    if not vector_a or not vector_b:
        return 0.0

    if len(vector_a) != len(vector_b):
        return 0.0

    dot_product = sum(a * b for a, b in zip(vector_a, vector_b))

    norm_a = math.sqrt(sum(a * a for a in vector_a))
    norm_b = math.sqrt(sum(b * b for b in vector_b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def retrieve_chunks(question: str, top_k: int = 4) -> list[dict]:
    """Retrieve document chunks using hybrid semantic and keyword search."""

    if not question.strip():
        return []

    if not DB_PATH.exists():
        raise FileNotFoundError(
            "Knowledge base not found. Run embedding_store.py first."
        )

    if top_k < 1:
        return []

    # 1. Expand the search query.
    expanded_question = expand_query(question)

    query_vector = generate_embedding(expanded_question)
    query_terms = tokenize(expanded_question)

    # 2. Load stored document chunks.
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT text, source, page, chunk_index, embedding
            FROM document_chunks
        """).fetchall()

    results = []

    # 3. Calculate hybrid relevance scores.
    for row in rows:
        try:
            stored_vector = json.loads(row["embedding"])
        except (json.JSONDecodeError, TypeError):
            continue

        semantic_score = cosine_similarity(
            query_vector,
            stored_vector
        )

        document_terms = tokenize(row["text"])

        if query_terms:
            keyword_score = (
                len(query_terms & document_terms) / len(query_terms)
            )
        else:
            keyword_score = 0.0

        ranking_score = (
            0.75 * semantic_score
            + 0.25 * keyword_score
        )

        results.append({
            "text": row["text"],
            "source": row["source"],
            "page": row["page"],
            "chunk_index": row["chunk_index"],
            "score": semantic_score,
            "keyword_score": keyword_score,
            "ranking_score": ranking_score
        })

    # 4. Sort by combined relevance score.
    results.sort(
        key=lambda item: item["ranking_score"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":

    question = input("\nEnter your question: ").strip()

    retrieved = retrieve_chunks(question, top_k=8)

    print("\nMost relevant passages:\n")

    for index, result in enumerate(retrieved, start=1):

        print(f"\n--- Result {index} ---")
        print(f"Semantic score: {result['score']:.4f}")
        print(f"Keyword score: {result['keyword_score']:.4f}")
        print(f"Combined score: {result['ranking_score']:.4f}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page']}")
        print(f"Chunk: {result['chunk_index']}")
        print(f"Text: {result['text']}")
