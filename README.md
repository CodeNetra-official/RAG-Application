# RAG-Application

A simple Retrieval Augmented Generation project for students.

The project reads text files, splits them into small chunks, stores those chunks in a FAISS vector database, retrieves the most relevant chunks for a question, and asks OpenAI to answer using only that context.

## Project Flow

1. Text files live in `data/sample_docs`.
2. LangChain loads the `.txt` files.
3. LangChain splits the text into chunks.
4. OpenAI embeddings convert each chunk into vectors.
5. FAISS stores and searches those vectors.
6. FastAPI exposes simple API endpoints.
7. The frontend calls the API and shows the answer plus source chunks.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your OpenAI API key.

Do not push `.env` to GitHub. It is already listed in `.gitignore`.

## Run

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://localhost:8000
```

## API Examples

Health check:

```bash
curl http://localhost:8000/api/health
```

Ask a question:

```bash
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is document text extraction?"}'
```

## Docker

```bash
docker build -t rag-document-text-extraction .
docker run --env-file .env -p 8000:8000 rag-document-text-extraction
```

## Teaching Notes

The most important file is `app/rag_pipeline.py`.

The pipeline is intentionally created in clear steps:

- `load_documents`
- `split_documents`
- `create_vector_store`
- `build_rag_chain`
- `ask_question`

This makes it easy to explain the complete RAG process in class.
