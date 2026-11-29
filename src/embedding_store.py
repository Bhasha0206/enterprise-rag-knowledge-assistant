
from pathlib import Path
import sqlite3
import json
import math

import ollama

from chunker import create_document_chunks
from document_processor import process_document


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "data" / "raw" / "company_policy.pdf"
DB_PATH = PROJECT_ROOT / "data" / "processed" / "knowledge_base.db"

EMBEDDING_MODEL = "nomic-embed-text"


def generate_embedding(text: str) -> list[float]:
    response = ollama.embeddings(
        model=EMBEDDING_MODEL,
        prompt=text
    )
    return response["embedding"]


def create_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            source TEXT NOT NULL,
            page INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            embedding TEXT NOT NULL
        )
    """)

    connection.commit()
    return connection


def store_chunks(chunks: list[dict]):
    connection = create_database()

    # Clear previous index before re-indexing
    connection.execute("DELETE FROM document_chunks")

    for index, chunk in enumerate(chunks, start=1):
        print(f"Embedding chunk {index}/{len(chunks)}...")

        embedding = generate_embedding(chunk["text"])

        connection.execute("""
            INSERT INTO document_chunks
            (text, source, page, chunk_index, embedding)
            VALUES (?, ?, ?, ?, ?)
        """, (
            chunk["text"],
            chunk["metadata"]["source"],
            chunk["metadata"]["page"],
            chunk["metadata"]["chunk_index"],
            json.dumps(embedding)
        ))

    connection.commit()
    connection.close()

    print(f"\nSuccessfully stored {len(chunks)} chunks.")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    documents = process_document(str(PDF_PATH))

    chunks = create_document_chunks(
        documents,
        source=PDF_PATH.name
    )

    store_chunks(chunks)
