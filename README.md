# Internal AI Assistant

A FastAPI-powered internal assistant that supports:
- user statistics via tool-enabled agent calls
- hosting cost calculation
- retrieval-augmented generation (RAG) over ingested text and PDF documents
- query logging and evaluation

## Project structure

- `main.py` - FastAPI application with endpoints for health checks, user creation, ingestion, querying, and evaluation
- `agent.py` - tool-enabled AI agent using `pydantic_ai` and `GroqModel`
- `rag.py` - RAG pipeline for ingesting text/PDF documents, storing vector embeddings in Chroma, and answering questions from document context
- `database.py` - SQLAlchemy database setup and session configuration
- `models.py` - SQLAlchemy ORM models for `User` and `QueryLog`
- `schemas.py` - Pydantic request models for API request validation
- `data/` - local file storage for uploaded PDFs
- `chroma_db/` - Chroma vector store persistence directory

## Features

- `POST /users` - create a new user
- `GET /users` - list all users
- `POST /ingest` - ingest raw text into the vector store
- `POST /ingest-pdf` - upload a PDF and ingest its text content into the vector store
- `POST /query` - ask the AI assistant a question and receive a response plus tool usage metadata
- `POST /eval` - evaluate multiple queries in batch

## How it works

### Agent and tools

The assistant is built with a `pydantic_ai` agent that can:
- count active users from the database
- calculate hosting cost
- perform RAG search over ingested internal documentation

When a query is processed, the agent can invoke one or more tool functions and returns the answer along with the tool route and sources.

### RAG pipeline

- Text ingestion splits raw text into chunks and stores embeddings in a Chroma vector store
- PDF ingestion loads pages via `PyPDFLoader`, chunks text, and stores both content and metadata
- Retrieval uses semantic similarity search on the vector store, then asks the Groq chat model to answer using the retrieved context

### Database

- Uses SQLAlchemy with `DATABASE_URL` from `.env`
- Tables are created automatically at startup
- `QueryLog` stores question, response, and route provenance

## Requirements

The project depends on packages including (but not limited to):

- `fastapi`
- `uvicorn`
- `python-dotenv`
- `sqlalchemy`
- `pydantic`
- `pydantic-ai`
- `groq`
- `langchain_text_splitters`
- `langchain_community`
- `psycopg2-binary` (or equivalent PostgreSQL driver)

## Environment variables

Create a `.env` file in the project root with values for:

```env
GROQ_API_KEY="your_groq_api_key"
DATABASE_URL="postgresql+psycopg2://user:password@host:port/database"
```


## Running locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   If a `requirements.txt` file is not present, install the libraries manually.

2. Configure `.env` with your API key and database URL.

3. Start the app:
   ```bash
   uvicorn main:app --reload
   ```

4. Visit the API docs at:
   ```
   http://127.0.0.1:8000/docs
   ```

## Example API usage

### Create a user

```http
POST /users
Content-Type: application/json

{ "name": "Alice", "active": true }
```

### Ingest raw text

```http
POST /ingest
Content-Type: application/json

{ "text": "Your knowledge base text goes here." }
```

### Ingest a PDF

Use multipart form uploads with `POST /ingest-pdf` and the file field named `file`.

### Query the assistant

```http
POST /query
Content-Type: application/json

{ "question": "How many active users are there?" }
```

### Evaluate multiple queries

```http
POST /eval
Content-Type: application/json

{ "queries": ["What is the onboarding process?", "How much does hosting cost for 10 users?"] }
```

## Notes

- The app creates the `data/` directory at startup to store uploaded PDF files.
- The RAG system persists embeddings in `chroma_db/`.
- `query_logs` are saved automatically for each query submitted to `/query`.
- The assistant uses the `openai/gpt-oss-120b` model via Groq for both tool orchestration and RAG answer generation.

## Improvements

Potential next steps for the project:
- add authentication and authorization
- support more document loaders and file formats
- add pagination for user and query log endpoints
- use async database sessions and endpoint handlers for scalability
- extract schema response models for cleaner API responses
