"""
ingest.py - Document Ingestion and Vector Store Module

Promtior Technical Challenge - RAG Chatbot
Author: Fernando Rey
Description: Handles loading text documents from the data/ directory,
    splitting them into chunks, generating embeddings via OpenAI,
    and persisting them in a FAISS vector store.
"""

import os

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Paths relative to the project root
VECTORSTORE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "vectorstore")
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def get_vectorstore() -> FAISS:
    """
    Load or create the FAISS vector store from Promtior website content.

    If a persisted vector store exists on disk (vectorstore/), it is loaded
    directly to avoid re-computing embeddings. Otherwise, text files from
    data/ are loaded, split into chunks, embedded using OpenAI's
    text-embedding-3-small model, and saved to disk for future use.

    Returns:
        FAISS: A ready-to-query FAISS vector store instance.
    """
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # If the vector store was already built, load it from disk
    if os.path.exists(VECTORSTORE_PATH):
        return FAISS.load_local(
            VECTORSTORE_PATH,
            embeddings,
            # Safe here because we control the index creation
            allow_dangerous_deserialization=True,
        )

    # Load all .txt files from the data/ directory
    loader = DirectoryLoader(
        DATA_PATH,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    documents = loader.load()

    # Split documents into overlapping chunks for better retrieval
    # chunk_size=1000 chars (~250 tokens) preserves section-level context
    # chunk_overlap=200 ensures sentences at boundaries aren't lost
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    splits = text_splitter.split_documents(documents)

    # Create FAISS index from document chunks and persist to disk
    vectorstore = FAISS.from_documents(splits, embeddings)
    vectorstore.save_local(VECTORSTORE_PATH)

    return vectorstore
