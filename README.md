# Promtior RAG Chatbot

**Author:** Fernando Rey
**Challenge:** Promtior Technical Challenge - RAG Chatbot
**Description:** A Retrieval-Augmented Generation (RAG) chatbot that answers questions about Promtior using content scraped from their website ([promtior.ai](https://www.promtior.ai)). Built with LangChain, LangServe, and OpenAI.

## Architecture

```
User Question --> LangServe API (FastAPI) --> LCEL RAG Chain
                                                  |
                                        FAISS Retriever (top 4 chunks)
                                                  |
                                        Prompt Template (context + question)
                                                  |
                                        ChatOpenAI (gpt-4o-mini)
                                                  |
                                        Answer --> User
```

## Tech Stack

- **LangChain** - RAG chain orchestration (LCEL)
- **LangServe** - REST API serving layer (FastAPI-based)
- **OpenAI** - Embeddings (`text-embedding-3-small`) and LLM (`gpt-4o-mini`)
- **FAISS** - Vector store for document embeddings
- **FastAPI** - Web framework (via LangServe)
- **Docker** - Containerization for deployment

## Project Structure

```
PromtiorChallenge/
├── app/
│   ├── __init__.py            # Package init
│   ├── server.py              # FastAPI + LangServe entry point
│   ├── chain.py               # LCEL RAG chain construction
│   └── ingest.py              # Document loading, splitting, FAISS creation
├── data/
│   ├── promtior_home.txt      # Scraped homepage content
│   ├── promtior_services.txt  # Scraped services page content
│   └── promtior_use_cases.txt # Scraped case studies content
├── doc/
│   ├── project_overview.md    # Project overview and implementation details
│   ├── component_diagram.md   # Component diagram (Mermaid)
│   └── aws_deployment.md      # AWS App Runner deployment guide
├── static/
│   └── index.html             # Chat frontend
├── vectorstore/               # Persisted FAISS index (auto-generated)
├── .env.example               # Environment variable template
├── .dockerignore               # Files excluded from Docker build
├── Dockerfile                 # Container config for AWS/Railway deployment
├── requirements.txt           # Python dependencies
└── README.md
```

## Setup

### Prerequisites

- Python 3.11+
- OpenAI API key

### Local Development

1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd PromtiorChallenge
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Create a `.env` file:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

4. Run the server:
   ```bash
   python -m app.server
   ```

   > **Windows note:** If you have conflicting Python installs, clear environment
   > overrides first and use the venv Python directly:
   > ```cmd
   > set PYTHONHOME=
   > set PYTHONPATH=
   > set PYTHONIOENCODING=utf-8
   > venv\Scripts\python.exe -m app.server
   > ```

5. Open your browser to:
   - **Chat UI**: http://localhost:8000/
   - **LangServe Playground**: http://localhost:8000/chat/playground/
   - **API Docs (Swagger)**: http://localhost:8000/docs

### Docker

```bash
docker build -t promtior-chatbot .
docker run -p 8000:8000 -e OPENAI_API_KEY=your-key promtior-chatbot
```

## API Usage

### Invoke endpoint

```bash
curl -X POST http://localhost:8000/chat/invoke \
  -H "Content-Type: application/json" \
  -d '{"input": {"question": "What services does Promtior offer?"}}'
```

### Stream endpoint

```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"input": {"question": "What services does Promtior offer?"}}'
```

## Deployment

### AWS App Runner (Recommended)

See the full step-by-step guide: [doc/aws_deployment.md](doc/aws_deployment.md)

Summary:
1. Build Docker image: `docker build -t promtior-chatbot .`
2. Push to Amazon ECR
3. Create App Runner service pointing to the ECR image
4. Set `OPENAI_API_KEY` and `PORT=8000` as environment variables
5. Set health check path to `/health`

### Railway (Alternative)

1. Push this repository to GitHub
2. Create a new project on [Railway](https://railway.com)
3. Link the GitHub repository
4. Set the `OPENAI_API_KEY` environment variable in Railway dashboard
5. Railway auto-detects the Dockerfile and deploys

## Sample Questions

- "What services does Promtior offer?"
- "When was the company founded?"
- "Tell me about the Blue Cross Blue Shield case study"
- "What industries does Promtior work with?"
- "What are Promtior's partners?"
- "How does Promtior help with GenAI adoption?"

## Documentation

See the [doc/](doc/) folder for:
- [Project Overview](doc/project_overview.md) - Implementation approach, challenges, and decisions
- [Component Diagram](doc/component_diagram.md) - System components and data flow
- [AWS Deployment Guide](doc/aws_deployment.md) - Step-by-step AWS App Runner deployment
