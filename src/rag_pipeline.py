
import json
import ollama

from retriever import retrieve_chunks


LLM_MODEL = "qwen2.5:3b"

TOP_K = 8
MAX_CONTEXT_CHUNKS = 3

MIN_SEMANTIC_SCORE = 0.55
MIN_KEYWORD_SCORE = 0.15


def select_relevant_chunks(retrieved: list[dict]) -> list[dict]:
    """Select the strongest retrieved passages."""

    if not retrieved:
        return []

    candidates = [
        chunk for chunk in retrieved
        if (
            chunk.get("score", 0) >= MIN_SEMANTIC_SCORE
            and chunk.get("keyword_score", 0) >= MIN_KEYWORD_SCORE
        )
    ]

    # If the combined filter is too strict, fall back to semantic
    # relevance rather than returning no context.
    if not candidates:
        candidates = [
            chunk for chunk in retrieved
            if chunk.get("score", 0) >= MIN_SEMANTIC_SCORE
        ]

    candidates.sort(
        key=lambda item: item.get("ranking_score", 0),
        reverse=True
    )

    return candidates[:MAX_CONTEXT_CHUNKS]


def build_prompt(question: str, context: str) -> str:
    """Build a grounded prompt with topic-specific instructions."""

    normalized = question.lower()
    topic_instructions = ""

    if any(term in normalized for term in [
        "annual leave", "vacation", "leave entitlement"
    ]):
        topic_instructions = """
ANNUAL LEAVE:
- State clearly whether the handbook specifies a number of leave days.
- Explain entitlement, accrual, carry-over, approval and payment
  only to the extent described in the passages.
- Include the stated request process and notice requirements.
- Include staffing and operational conditions if stated.
- Explain any stated relationship with employment contracts
  and applicable law.
- Do not invent a numerical entitlement.
- Do not say a requirement is absent when the passages describe it.
- Do not add a list of unrelated missing requirements.
- Do not contradict information already included in your answer.
"""

    elif any(term in normalized for term in [
        "remote", "work from home", "hybrid"
    ]):
        topic_instructions = """
REMOTE WORK:
- Explain whether the role is suitable for remote work.
- Include the manager approval requirements if stated.
- Include security requirements and applicable local rules.
- Explain availability during agreed working hours.
- Include confidentiality, approved systems and the required
  working environment when stated.
- Do not omit conditions or qualifications.
"""

    elif any(term in normalized for term in [
        "leaves the company",
        "leave the company",
        "leaving the company",
        "employee departure",
        "employee exit",
        "resignation"
    ]):
        topic_instructions = """
EMPLOYEE DEPARTURE:
Cover the relevant documented requirements for:
- Notice and resignation.
- Handover and credential transfer.
- Return of company property.
- Final wages, accrued leave, expenses and benefits.
- Continuing post-employment obligations.

Exclude unrelated disciplinary provisions.
"""

    elif any(term in normalized for term in [
        "harassment", "bullying", "discrimination"
    ]):
        topic_instructions = """
HARASSMENT:
- Identify all reporting channels stated in the passages.
- Explain when an employee may bypass their manager.
- Include confidentiality and protection against retaliation
  if the document states them.
"""

    return f"""
You are an enterprise company-policy assistant.

Answer using ONLY the supplied document passages.

STRICT RULES:
1. Do not use outside knowledge.
2. Do not invent policies, dates, numbers or procedures.
3. Include relevant facts explicitly stated in the passages.
4. Preserve important conditions and qualifications.
5. Do not introduce unrelated policy information.
6. If the passages do not contain a requested detail, say
   that the detail is not specified in the supplied passages.
7. Do not confuse a rule governed by an employment contract
   or applicable law with a rule that is completely absent.
8. Never invent section numbers, page numbers or source names.
9. Do not contradict yourself.
10. Do not repeat the same fact in different wording.

{topic_instructions}

Write a concise but complete answer.
Use bullet points where appropriate.
Do not generate citations or passage IDs.

Return ONLY valid JSON in this exact structure:
{{
    "answer": "Your complete answer as a single string."
}}

DOCUMENT PASSAGES:
{context}

EMPLOYEE QUESTION:
{question}
"""


def generate_answer(question: str) -> str:
    """Retrieve evidence and generate an answer with source references."""

    if not question or not question.strip():
        return "Please enter a question."

    retrieved = retrieve_chunks(question, top_k=TOP_K)
    relevant = select_relevant_chunks(retrieved)

    if not relevant:
        return (
            "I couldn't find sufficiently relevant information "
            "in the available company documents."
        )

    context_parts = []

    for index, chunk in enumerate(relevant, start=1):
        context_parts.append(
            f"""
[PASSAGE {index}]
Source: {chunk['source']}
Page: {chunk['page']}
Text:
{chunk['text']}
"""
        )

    context = "\n".join(context_parts)
    prompt = build_prompt(question, context)

    response = None
    raw_content = None

    try:
        response = ollama.chat(
            model=LLM_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            format="json",
            options={
                "temperature": 0,
                "num_predict": 700
            }
        )

        raw_content = response["message"]["content"]
        result = json.loads(raw_content)

    except json.JSONDecodeError as error:
        print("\nJSON PARSING ERROR:", error)
        print("RAW MODEL RESPONSE:")
        print(repr(raw_content))

        return "The model returned invalid JSON. Check the terminal."

    except (KeyError, TypeError) as error:
        print("\nRESPONSE STRUCTURE ERROR:", error)
        print("RAW RESPONSE:", repr(response))

        return "The model returned an unexpected response format."

    except Exception as error:
        print("\nOLLAMA ERROR:", repr(error))
        return f"Unable to generate an answer: {error}"

    if not isinstance(result, dict):
        print("INVALID JSON STRUCTURE:", repr(result))
        return "The model returned an unexpected JSON structure."

    answer = result.get("answer", "")

    if isinstance(answer, list):
        answer = "\n".join(
            str(item).strip()
            for item in answer
            if item is not None and str(item).strip()
        )

    if not isinstance(answer, str) or not answer.strip():
        print("EMPTY OR INVALID ANSWER:", repr(result))
        return "I couldn't generate a verifiable answer."

    # Cite each unique source/page pair once.
    citations = []
    seen_references = set()

    for chunk in relevant:
        source = chunk.get("source", "Unknown source")
        page = chunk.get("page", "Unknown page")

        reference = (source, page)

        if reference not in seen_references:
            seen_references.add(reference)
            citations.append(
                f"[Source: {source}, Page: {page}]"
            )

    return (
        answer.strip()
        + "\n\nSources:\n"
        + "\n".join(f"- {citation}" for citation in citations)
    )
