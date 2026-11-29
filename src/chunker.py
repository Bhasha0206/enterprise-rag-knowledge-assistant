
import re
from pathlib import Path

from document_processor import process_document


CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200


HEADING_PATTERNS = [
    # Examples: "SECTION 4: LEAVE" or "Chapter 2 - Employment"
    re.compile(
        r"^\s*(?:section|chapter|policy)\s+\d+(?:\.\d+)*"
        r"(?:\s*[:.\-]\s*|\s+).{2,100}$",
        re.IGNORECASE
    ),

    # Examples: "4. Annual Leave", "4.2 Carry-over"
    re.compile(
        r"^\s*\d+(?:\.\d+){0,3}[.)]?\s+[A-Z][^\n]{2,100}$"
    ),
]


def is_section_heading(line: str) -> bool:
    """Return True when a line looks like a numbered policy heading."""

    cleaned = line.strip()

    if not cleaned or len(cleaned) > 110:
        return False

    return any(pattern.match(cleaned) for pattern in HEADING_PATTERNS)


def is_contents_page(text: str) -> bool:
    """Identify pages that contain only a table of contents."""

    first_line = next(
        (
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ),
        ""
    )

    return first_line.lower() in {
        "contents",
        "table of contents"
    }


def split_into_sections(text: str) -> list[dict]:
    """Split document text at detected section headings."""

    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    sections = []
    current_heading = None
    current_lines = []

    for line in lines:
        cleaned = line.strip()

        if not cleaned:
            continue

        if is_section_heading(cleaned):
            if current_lines:
                sections.append({
                    "heading": current_heading,
                    "text": "\n".join(current_lines).strip()
                })

            current_heading = cleaned
            current_lines = []

        else:
            current_lines.append(cleaned)

    if current_lines:
        sections.append({
            "heading": current_heading,
            "text": "\n".join(current_lines).strip()
        })

    if not sections and text.strip():
        sections.append({
            "heading": None,
            "text": text.strip()
        })

    return sections


def split_long_text(text: str) -> list[str]:
    """Split long text into sentences, with a word-based fallback."""

    text = " ".join(text.split())

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    result = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        if len(sentence) <= CHUNK_SIZE:
            result.append(sentence)
            continue

        # Split an oversized sentence by words.
        words = sentence.split()
        current_words = []

        for word in words:
            candidate = " ".join(current_words + [word])

            if len(candidate) <= CHUNK_SIZE:
                current_words.append(word)
            else:
                if current_words:
                    result.append(" ".join(current_words))

                current_words = [word]

        if current_words:
            result.append(" ".join(current_words))

    return result


def pack_sentences(sentences: list[str]) -> list[str]:
    """Pack sentences into size-limited chunks with overlap."""

    chunks = []
    current = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        candidate = " ".join(current + [sentence])

        if len(candidate) <= CHUNK_SIZE:
            current.append(sentence)
            continue

        if current:
            chunks.append(" ".join(current))

        # Build overlap from the previous chunk.
        overlap = []
        overlap_length = 0

        for previous in reversed(current):
            added_length = len(previous) + (1 if overlap else 0)

            if overlap_length + added_length > CHUNK_OVERLAP:
                break

            overlap.insert(0, previous)
            overlap_length += added_length

        # Remove overlap until the next sentence fits.
        while overlap and len(" ".join(overlap + [sentence])) > CHUNK_SIZE:
            overlap.pop(0)

        current = overlap + [sentence]

    if current:
        chunks.append(" ".join(current))

    return chunks


def split_into_chunks(text: str) -> list[str]:
    """Split text without section metadata."""

    sentences = split_long_text(text)
    return pack_sentences(sentences)


def split_section_into_chunks(section: dict) -> list[str]:
    """Chunk one section without crossing into another section."""

    heading = section.get("heading")
    body = section.get("text", "")

    sentences = split_long_text(body)
    body_chunks = pack_sentences(sentences)

    if not body_chunks and heading:
        return [heading]

    if heading:
        heading_prefix = f"{heading}\n"

        return [
            heading_prefix + chunk
            for chunk in body_chunks
        ]

    return body_chunks


def create_document_chunks(
    documents: list[dict],
    source: str
) -> list[dict]:

    all_chunks = []

    for document in documents:

        page_text = document["text"].strip()

        # Skip the table of contents page.
        if is_contents_page(page_text):
            continue

        page = document["page"]
        sections = split_into_sections(page_text)

        page_chunk_index = 0

        for section_number, section in enumerate(sections, start=1):

            section_chunks = split_section_into_chunks(section)

            for chunk in section_chunks:

                all_chunks.append({
                    "text": chunk,
                    "metadata": {
                        "source": source,
                        "page": page,
                        "chunk_index": page_chunk_index,
                        "section": section.get("heading"),
                        "section_index": section_number
                    }
                })

                page_chunk_index += 1

    return all_chunks


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parents[1]
    pdf_path = project_root / "data" / "raw" / "company_policy.pdf"

    documents = process_document(str(pdf_path))

    chunks = create_document_chunks(
        documents,
        source=pdf_path.name
    )

    print(f"Total pages: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    oversized = [
        chunk for chunk in chunks
        if len(chunk["text"]) > CHUNK_SIZE
    ]

    print(f"Oversized chunks: {len(oversized)}")

    for chunk in chunks[:10]:
        print("\n----------------------------")
        print(f"Metadata: {chunk['metadata']}")
        print(f"Text length: {len(chunk['text'])}")
        print(f"Text: {chunk['text'][:400]}")
