# Enterprise RAG Knowledge Assistant

A locally running Retrieval-Augmented Generation (RAG) application that allows employees to ask questions about company documents and receive context-grounded answers with source references.

Built using Python, Streamlit, Ollama, Qwen 2.5, Nomic embeddings and SQLite.

## Overview

The Enterprise RAG Knowledge Assistant enables users to upload company policy documents and ask natural-language questions about their contents.

Instead of relying entirely on an LLM's pretrained knowledge, the application retrieves relevant passages from uploaded documents and supplies them as context to the language model.

The system is designed to:
- Extract content from PDF, DOCX and TXT documents.
- Split documents into smaller, section-aware chunks.
- Generate vector embeddings using Nomic Embed Text.
- Store document chunks and embeddings in SQLite.
- Retrieve relevant passages using semantic and keyword-based search.
- Generate grounded answers using Qwen 2.5 through Ollama.
- Display source document names and page references.
- Evaluate answers using a basic keyword-based test suite.

## Architecture

```text
             Company Documents
              PDF / DOCX / TXT
                     |
                     v
          Document Processing
                     |
                     v
           Section-Aware Chunking
                     |
                     v
          Embedding Generation
           (Nomic Embed Text)
                     |
                     v
              SQLite Storage
                     |
                     v
             User Question
                     |
                     v
           Hybrid Retrieval
          (Semantic + Keyword)
                     |
                     v
           Relevant Passages
                     |
                     v
           Qwen 2.5 via Ollama
                     |
                     v
          Grounded Answer
                     |
                     v
          Source Page References
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| User interface | Streamlit |
| Language model | Qwen 2.5 3B |
| LLM runtime | Ollama |
| Embedding model | Nomic Embed Text |
| Database | SQLite |
| Semantic retrieval | Cosine similarity |
| Keyword retrieval | Custom Python implementation |
| Document processing | pypdf, python-docx |
| Evaluation | Custom Python test suite |

## Project Structure

```text
enterprise-rag-knowledge-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── .gitkeep
│   │
│   └── processed/
│       └── .gitkeep
│
├── src/
│   ├── document_processor.py
│   ├── chunker.py
│   ├── embedding_store.py
│   ├── retriever.py
│   ├── rag_pipeline.py
│   └── test_llm.py
│
└── tests/
    └── evaluate_rag.py
```

## Prerequisites

Install the following before running the project:

- Python 3.10 or later
- Ollama
- Git

The application uses locally running Ollama models.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/enterprise-rag-knowledge-assistant.git

cd enterprise-rag-knowledge-assistant
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv

.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 4. Install Ollama models

Make sure Ollama is installed and running.

Pull the language model:

```bash
ollama pull qwen2.5:3b
```

Pull the embedding model:

```bash
ollama pull nomic-embed-text
```

### 5. Add company documents

Place your supported documents inside:

```text
data/raw/
```

Supported formats:
- PDF
- DOCX
- TXT

### 6. Build the knowledge base

Run:

```bash
py src/embedding_store.py
```

This process:
1. Reads documents from the raw data directory.
2. Extracts document content.
3. Creates section-aware text chunks.
4. Generates embeddings.
5. Stores chunks and embeddings in the SQLite database.

The generated database is saved at:

```text
data/processed/knowledge_base.db
```

**Important:** The current indexing script processes `company_policy.pdf` specifically. If you want to index a different document, update the PDF path in `src/embedding_store.py` first. Re-indexing replaces the existing document index.

### 7. Run the application

```bash
py -m streamlit run app.py
```

Open the local Streamlit URL displayed in the terminal.

## How It Works

### 1. Document Processing

The document processor extracts text from supported document formats while preserving page information where available.

### 2. Section-Aware Chunking

Documents are divided into smaller chunks using section headings, sentence boundaries and overlapping text.

Current chunking configuration:

| Parameter | Value |
|---|---:|
| Chunk size | 1,200 characters |
| Chunk overlap | 200 characters |

### 3. Embedding Generation

The Nomic Embed Text model converts document chunks into numerical vector representations.

### 4. Storage

SQLite stores:
- Document text
- Source filename
- Page number
- Chunk index
- Serialized embedding vectors

### 5. Hybrid Retrieval

The retriever combines:
- Semantic similarity using cosine similarity.
- Keyword matching using token overlap.

The combined retrieval score is used to rank relevant passages.

### 6. Answer Generation

The retrieved passages are passed to Qwen 2.5 3B through Ollama.

The model generates an answer using the supplied document context. Source references are assembled by the Python application from the retrieved passages.

## Evaluation

The project includes a basic evaluation script:

```bash
py tests/evaluate_rag.py
```

The evaluation suite tests five scenarios:

| Test case | Expected behaviour |
|---|---|
| Employee departure | Retrieve relevant departure requirements |
| Remote working | Identify remote work conditions |
| Harassment reporting | Identify reporting channels and protections |
| Annual leave | Explain entitlement and approval rules |
| Unsupported question | Refuse to invent an answer |

### Latest Evaluation Results

| Metric | Result |
|---|---:|
| Total test cases | 5 |
| Passed | 4 |
| Failed | 0 |
| Review | 1 |

The remaining review concerns an expected-term mismatch in the annual leave test.

**Evaluation limitation:** The current evaluation uses keyword matching. A passing result does not independently establish factual accuracy, completeness or citation correctness.

## Limitations

- The application currently uses a local SQLite database rather than a dedicated vector database.
- The indexing script is configured for a specific PDF file and requires modification for other indexing workflows.
- Retrieval quality depends on document extraction, chunking and relevance scoring.
- Source references identify retrieved document pages; they are not independently verified at the individual-claim level.
- The evaluation suite is a basic test harness, not a comprehensive RAG benchmarking framework.
- The local Ollama models require sufficient system resources.
- The project is a prototype and does not currently implement enterprise authentication, access control, audit logging or production deployment.

## Future Improvements

Potential next steps include:

- Support indexing multiple documents in one operation.
- Improve retrieval evaluation using precision, recall and faithfulness metrics.
- Add claim-level citation verification.
- Introduce document-level access control.
- Add conversation history and follow-up questions.
- Explore dedicated vector databases such as Qdrant.
- Containerize the application using Docker.
- Deploy the application to a cloud environment.

## Author

Madina Bhasha Mohammad

Master's Student – Computer Science  
Specialization: Big Data and Artificial Intelligence

GitHub: https://github.com/Bhasha0206

LinkedIn: Add your LinkedIn profile URL

---

## License

This project is available under the MIT License. Add a `LICENSE` file to the repository if you intend to distribute it under that license.