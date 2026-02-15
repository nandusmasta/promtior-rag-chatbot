# Component Diagram

**Author:** Fernando Rey
**Challenge:** Promtior Technical Challenge - RAG Chatbot

## System Component Diagram

The following diagram shows all components involved in the solution and their interactions, from the moment a question is received by the chatbot until the response is given.

```mermaid
flowchart TD
    User([User / Browser])

    subgraph Frontend
        ChatUI[Chat UI\nstatic/index.html]
    end

    subgraph Server["FastAPI Server (app/server.py)"]
        LangServe[LangServe\n/chat/invoke\n/chat/stream\n/chat/playground]
    end

    subgraph RAGChain["RAG Chain (app/chain.py)"]
        Input[Input Parser\nitemgetter - question]
        Retriever[FAISS Retriever\nTop 4 similar chunks]
        FormatDocs[Format Documents\nJoin chunks into context string]
        Prompt[Prompt Template\nContext + Question]
        LLM[ChatOpenAI\ngpt-4o-mini\ntemperature=0]
        OutputParser[StrOutputParser\nPlain text answer]
    end

    subgraph VectorStore["Vector Store (app/ingest.py)"]
        FAISS[(FAISS Index\nvectorstore/)]
    end

    subgraph DataLayer["Data Layer"]
        TXT1[promtior_home.txt]
        TXT2[promtior_services.txt]
        TXT3[promtior_use_cases.txt]
    end

    subgraph ExternalAPIs["External APIs (OpenAI)"]
        EmbeddingsAPI[OpenAI Embeddings API\ntext-embedding-3-small]
        ChatAPI[OpenAI Chat API\ngpt-4o-mini]
    end

    User -->|1. Sends question| ChatUI
    ChatUI -->|2. POST /chat/invoke| LangServe
    LangServe -->|3. Invokes chain| Input
    Input -->|4. Extracts question| Retriever
    Retriever -->|5. Similarity search| FAISS
    FAISS -.->|Loaded at startup| VectorStore
    TXT1 -.->|Ingested at build time| VectorStore
    TXT2 -.->|Ingested at build time| VectorStore
    TXT3 -.->|Ingested at build time| VectorStore
    VectorStore -.->|Embeddings computed via| EmbeddingsAPI
    Retriever -->|6. Returns top 4 chunks| FormatDocs
    FormatDocs -->|7. Context string| Prompt
    Input -->|4b. Question passthrough| Prompt
    Prompt -->|8. Formatted prompt| LLM
    LLM -->|9. Calls API| ChatAPI
    ChatAPI -->|10. LLM response| LLM
    LLM -->|11. Raw response| OutputParser
    OutputParser -->|12. Plain text answer| LangServe
    LangServe -->|13. JSON response| ChatUI
    ChatUI -->|14. Displays answer| User

    style User fill:#e1bee7,stroke:#7b1fa2
    style ChatUI fill:#bbdefb,stroke:#1976d2
    style LangServe fill:#c8e6c9,stroke:#388e3c
    style FAISS fill:#fff9c4,stroke:#f9a825
    style LLM fill:#ffccbc,stroke:#e64a19
    style ChatAPI fill:#ffccbc,stroke:#e64a19
    style EmbeddingsAPI fill:#ffccbc,stroke:#e64a19
```

## Data Flow Description

### At Build Time (one-time ingestion)

1. Text files in `data/` are loaded by `DirectoryLoader`
2. Documents are split into ~1000-character chunks with 200-character overlap
3. Each chunk is sent to OpenAI's Embeddings API (`text-embedding-3-small`) to generate a vector
4. Vectors and documents are stored in a FAISS index and persisted to `vectorstore/`

### At Query Time (per user question)

| Step | Component | Action |
|------|-----------|--------|
| 1 | User / Browser | Types a question in the Chat UI |
| 2 | Chat UI | Sends POST request to `/chat/invoke` with `{"input": {"question": "..."}}` |
| 3 | LangServe | Receives the request and invokes the LCEL chain |
| 4 | Input Parser | Extracts the `"question"` string from the input dict |
| 5 | FAISS Retriever | Embeds the question and performs cosine similarity search against stored vectors |
| 6 | Format Documents | Joins the top 4 retrieved chunks into a single context string |
| 7 | Prompt Template | Combines the context and question into a structured prompt |
| 8 | ChatOpenAI | Sends the prompt to OpenAI's gpt-4o-mini API |
| 9 | OpenAI Chat API | Generates an answer grounded in the provided context |
| 10 | StrOutputParser | Extracts the plain text answer from the LLM response |
| 11 | LangServe | Returns the answer as a JSON response `{"output": "..."}` |
| 12 | Chat UI | Displays the answer to the user |

## Component Responsibilities

| Component | File | Responsibility |
|-----------|------|----------------|
| **Chat UI** | `static/index.html` | User interface for submitting questions and viewing answers |
| **LangServe** | `app/server.py` | REST API layer exposing the chain as HTTP endpoints |
| **RAG Chain** | `app/chain.py` | Orchestrates retrieval, prompt formatting, and LLM invocation |
| **Ingestion** | `app/ingest.py` | Document loading, text splitting, embedding, and FAISS index creation |
| **FAISS Index** | `vectorstore/` | Persisted vector database for fast similarity search |
| **Data Files** | `data/*.txt` | Source knowledge base scraped from promtior.ai |
| **OpenAI APIs** | External | Provides embedding generation and language model inference |
