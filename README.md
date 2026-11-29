
# Enterprise RAG Knowledge Assistant

A local Retrieval-Augmented Generation (RAG) application that allows users to upload company documents and ask questions using natural language.

The assistant retrieves relevant document passages and generates answers with source and page references.

## Features

- Upload PDF, DOCX and TXT documents.
- Extract and process document text.
- Split documents into searchable chunks.
- Generate embeddings using Ollama.
- Store embeddings and document metadata in SQLite.
- Retrieve relevant passages using hybrid semantic and keyword search.
- Generate answers using a locally running LLM.
- Display source document and page citations.
- Streamlit-based interactive interface.
- Local processing without external LLM API calls.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| LLM | Qwen 2.5 3B |
| Embeddings | Nomic Embed Text |
| LLM runtime | Ollama |
| Vector storage | SQLite |
| Similarity search | Cosine similarity |
| Document extraction | PyPDF, python-docx |
| Frontend | Streamlit |

## Architecture

```text
             User
               |
               v
         Streamlit UI
               |
               v
        RAG Pipeline
               |
        +------+------+
        |             |
        v             v
    Retriever      Ollama LLM
        |
        v
  Hybrid Search
        |
        v
  SQLite Database
        |
        v
  Retrieved Chunks
        |
        v
  Grounded Answer
        |
        v
  Source Citations
```

## Project Structure

```text
enterprise-rag-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│   ├── document_processor.py
│   ├── chunker.py
│   ├── embedding_store.py
│   ├── retriever.py
│   └── rag_pipeline.py
│
└── tests/
    └── evaluate_rag.py
```

## Requirements

- Python 3.11 or later
- Ollama
- Git

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/enterprise-rag-assistant.git
cd enterprise-rag-assistant
```

### 2. Create a virtual environment

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
py -m pip install -r requirements.txt
```

### 4. Install Ollama models

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Make sure Ollama is running before launching the application.

### 5. Start the application

```powershell
py -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## Usage

1. Open the Streamlit application.
2. Upload PDF, DOCX or TXT documents.
3. Click **Index documents**.
4. Wait for document processing and embedding generation.
5. Ask questions in the chat interface.
6. Review the generated answers and source citations.

**Important:** Indexing replaces the existing knowledge base. Upload all documents you want indexed together.

## Evaluation

Run the evaluation script:

```powershell
py tests/evaluate_rag.py
```

The script tests employee departure, remote working, harassment reporting, annual leave and unsupported questions.

## Limitations

- DOCX page references are not reliable because extracted DOCX text is currently treated as page 1.
- SQLite stores embeddings, while similarity calculations are performed in Python.
- Citation IDs are checked against retrieved passages, but individual claims are not independently verified against their sources.
- Answer quality depends on document extraction, chunking, retrieval and model performance.
- The current application is a local MVP, not a production enterprise deployment.

## Privacy

Documents and embeddings are stored locally. Do not upload confidential company documents to a public GitHub repository.

## Future Improvements

- Section-aware document chunking.
- Stronger citation verification.
- Improved hybrid retrieval and reranking.
- Support for scanned PDFs using OCR.
- Document deletion and incremental indexing.
- Automated retrieval and answer-quality evaluation.
- Authentication and multi-user support.

## License

MIT License
