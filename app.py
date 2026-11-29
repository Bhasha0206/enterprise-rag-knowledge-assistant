
import sys
from pathlib import Path

import streamlit as st


# Make src modules importable
PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_PATH))

from document_processor import process_document
from chunker import create_document_chunks
from embedding_store import store_chunks, DB_PATH
from rag_pipeline import generate_answer


RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)


# Page configuration
st.set_page_config(
    page_title="Enterprise RAG Assistant",
    page_icon="📚",
    layout="wide"
)


# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []


# Sidebar
with st.sidebar:
    st.title("📚 Knowledge Base")

    st.write(
        "Upload company documents to create or update "
        "your searchable knowledge base."
    )

    uploaded_files = st.file_uploader(
        "Upload documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if st.button(
        "Index documents",
        disabled=not uploaded_files,
        use_container_width=True
    ):

        all_chunks = []

        try:
            with st.spinner("Processing and indexing documents..."):

                for uploaded_file in uploaded_files:

                    file_path = RAW_DIR / Path(uploaded_file.name).name

                    file_path.write_bytes(uploaded_file.getvalue())

                    documents = process_document(str(file_path))

                    if not documents:
                        st.warning(
                            f"No extractable text found in "
                            f"{uploaded_file.name}"
                        )
                        continue

                    chunks = create_document_chunks(
                        documents,
                        source=uploaded_file.name
                    )

                    all_chunks.extend(chunks)

                if all_chunks:
                    store_chunks(all_chunks)

                    st.session_state.messages = []

                    st.success(
                        f"Successfully indexed {len(all_chunks)} chunks."
                    )
                else:
                    st.error("No text could be extracted from the uploads.")

        except Exception as error:
            st.error(f"Indexing failed: {error}")

    st.divider()

    if DB_PATH.exists():
        st.success("Local knowledge database found.")
    else:
        st.warning("No knowledge database found yet.")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# Main application
st.title("Enterprise RAG Knowledge Assistant")

st.caption(
    "Ask questions about your company documents. "
    "Answers are generated using locally stored document knowledge."
)

st.divider()


# Display conversation history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
question = st.chat_input("Ask a question about your documents...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching documents and generating answer..."):

            try:
                answer = generate_answer(question)

            except Exception as error:
                answer = f"An error occurred: {error}"

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
