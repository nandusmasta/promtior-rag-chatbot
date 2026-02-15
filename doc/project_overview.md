# Project Overview

**Author:** Fernando Rey
**Challenge:** Promtior Technical Challenge - RAG Chatbot

## Summary

This project implements a chatbot assistant that uses the RAG (Retrieval Augmented Generation) architecture to answer questions about Promtior, an AI consulting company. The chatbot is built using the LangChain library with LangServe, uses OpenAI for embeddings and language model inference, and is containerized with Docker for deployment on Railway.

## Approach

### 1. Data Collection

The first step was gathering content from the Promtior website (https://www.promtior.ai). Since the website is built on Wix and renders content dynamically via JavaScript, standard HTTP requests could not capture the full rendered text. The content was extracted using browser-based scraping and organized into three plain text files:

- **promtior_home.txt** - Company overview, services summary, business areas, partners, and key results from the homepage.
- **promtior_services.txt** - Detailed descriptions of each service offering, team composition, consulting areas, and industry experience from the services page.
- **promtior_use_cases.txt** - Case studies for Blue Cross Blue Shield (healthcare), FAS (forestry), and Handy (fintech) from the use-cases page.

Each file is structured with clear section headers and a source URL line for metadata and provenance.

### 2. Document Ingestion Pipeline

The ingestion module (`app/ingest.py`) handles transforming raw text into a queryable vector store:

- **Loading**: Uses LangChain's `DirectoryLoader` with `TextLoader` to load all `.txt` files from the `data/` directory.
- **Splitting**: Uses `RecursiveCharacterTextSplitter` with `chunk_size=1000` and `chunk_overlap=200`. The chunk size of ~250 tokens preserves enough context per chunk (e.g., a full service description or case study section), while the 200-character overlap ensures sentences at chunk boundaries are not lost.
- **Embedding**: Uses OpenAI's `text-embedding-3-small` model. This model is cost-effective and produces 1536-dimensional vectors, which is more than sufficient for a corpus of ~3 pages.
- **Storage**: Uses FAISS (Facebook AI Similarity Search) as the vector store. FAISS was chosen over Chroma because it is simpler (no server process, just two index files), and the dataset is small enough (~30-40 chunks) to fit entirely in memory.
- **Caching**: The FAISS index is persisted to disk (`vectorstore/`) after first creation. On subsequent startups, the index is loaded from disk, avoiding redundant embedding API calls.

### 3. RAG Chain Construction

The RAG chain (`app/chain.py`) is built using LangChain Expression Language (LCEL), the modern composable approach recommended by LangChain:

- **Retriever**: Configured to return the top 4 most similar chunks per query (`search_kwargs={"k": 4}`). Given the small corpus, 4 chunks typically cover the relevant section plus surrounding context.
- **Prompt Template**: Instructs the LLM to answer ONLY from the provided context. If the context doesn't contain the answer, it responds with a helpful redirect to Promtior's website. This prevents hallucination.
- **LLM**: Uses `gpt-4o-mini` with `temperature=0` for deterministic, factual responses appropriate for a company FAQ chatbot.
- **Output Parsing**: `StrOutputParser` converts the LLM response to a plain string.

The LCEL pattern uses `RunnableParallel` to run the retriever and question passthrough in parallel, then pipes through the prompt, LLM, and output parser.

### 4. API Server

The server (`app/server.py`) uses FastAPI (via LangServe) to expose the RAG chain as a REST API:

- **LangServe** automatically generates `/chat/invoke` (synchronous), `/chat/stream` (streaming), and `/chat/playground/` (interactive UI) endpoints.
- **CORS** is enabled for all origins to support the frontend and LangServe playground.
- A custom root endpoint (`/`) serves the chat frontend.
- The `PORT` environment variable is read for Railway deployment compatibility.

### 5. Frontend

A lightweight chat interface (`static/index.html`) built with vanilla HTML, CSS, and JavaScript. It sends POST requests to `/chat/invoke` and displays the chatbot's responses. No build tools or frameworks required.

## Implementation Logic

The end-to-end flow when a user asks a question:

1. User types a question in the chat UI or calls the API directly
2. The question is sent as a POST request to `/chat/invoke`
3. LangServe passes the input to the LCEL chain
4. The chain extracts the question string and queries the FAISS retriever
5. FAISS computes cosine similarity between the question embedding and all stored chunk embeddings
6. The top 4 most relevant chunks are returned
7. The chunks are formatted into a context string
8. The context and question are injected into the prompt template
9. The prompt is sent to OpenAI's gpt-4o-mini model
10. The LLM generates an answer grounded in the provided context
11. The response is parsed to a string and returned to the user

## Challenges Encountered and Solutions

### Challenge 1: Wix Dynamic Content

**Problem:** The Promtior website is built on Wix, which renders content via JavaScript. Standard HTTP requests (like `requests.get()`) only return the JavaScript framework code, not the actual page content.

**Solution:** Used browser-based content extraction to capture the fully rendered text from each page, then saved it as structured plain text files. This approach also allowed manual curation of the content to ensure quality.

### Challenge 2: Windows Python Environment Conflicts

**Problem:** The development machine had multiple Python versions (3.10 and 3.11) with conflicting system-level environment variables (`PYTHONHOME`, `PYTHONPATH`) pointing to Python 3.10, which caused module mismatch errors even inside a Python 3.11 virtual environment.

**Solution:** Used explicit venv Python path (`venv\Scripts\python.exe`) instead of relying on `activate`, and cleared conflicting environment variables before running.

### Challenge 3: LangServe Unicode on Windows

**Problem:** LangServe's startup banner uses Unicode box-drawing characters that Windows' default cp1252 encoding cannot render, causing a `UnicodeEncodeError` crash at startup.

**Solution:** Set `PYTHONIOENCODING=utf-8` environment variable before running the server. This is also set in the Dockerfile via `ENV PYTHONIOENCODING=utf-8`.

## Key Technical Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Chain style | LCEL (not legacy chains) | Modern, composable, streaming-native, LangServe compatible |
| Vector store | FAISS | Simple, no server process, sufficient for small corpus |
| Embedding model | text-embedding-3-small | Cost-effective for ~3 pages of content |
| LLM | gpt-4o-mini | Good reasoning quality at low cost |
| Text splitting | 1000 chars / 200 overlap | Balances context preservation with retrieval precision |
| Retrieval count | k=4 | Covers relevant sections without diluting context |
| Chat history | None (single-turn Q&A) | Matches the stated requirements; avoids unnecessary complexity |
| Deployment | Docker + Railway | Simple, Dockerfile-based, free tier available |
