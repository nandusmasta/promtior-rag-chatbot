"""
server.py - FastAPI + LangServe Application Entry Point

Promtior Technical Challenge - RAG Chatbot
Author: Fernando Rey
Description: Main server module that creates the FastAPI application,
    configures CORS, registers the RAG chain with LangServe, and
    serves the chat frontend. LangServe exposes /chat/invoke,
    /chat/stream, and /chat/playground/ endpoints automatically.
"""

import os

from dotenv import load_dotenv

# Load environment variables from .env BEFORE any LangChain/OpenAI imports,
# since those libraries read OPENAI_API_KEY from the environment at import time.
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from langserve import add_routes

from app.chain import create_chain

# --- FastAPI Application Setup ---
app = FastAPI(
    title="Promtior Chatbot",
    version="1.0",
    description="RAG chatbot for Promtior AI consulting company",
)

# Enable CORS for all origins (needed for LangServe playground and frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- RAG Chain Registration ---
# The chain is created once at startup and stays in memory.
# LangServe automatically exposes: /chat/invoke, /chat/stream, /chat/playground/
chain = create_chain()
add_routes(app, chain, path="/chat")

# --- Static Frontend ---
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")


@app.get("/")
async def root():
    """Serve the chat frontend at the root URL."""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/health")
async def health():
    """Health check endpoint for AWS App Runner and monitoring."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    # PORT env var is set by Railway in production; defaults to 8000 locally
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
