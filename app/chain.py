"""
chain.py - RAG Chain Construction Module

Promtior Technical Challenge - RAG Chatbot
Author: Fernando Rey
Description: Builds the LCEL (LangChain Expression Language) RAG chain
    that retrieves relevant context from the FAISS vector store and
    generates answers using OpenAI's gpt-4o-mini model.
"""

from operator import itemgetter

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable, RunnableParallel
from langchain_openai import ChatOpenAI

from app.ingest import get_vectorstore

# Prompt template instructs the LLM to answer strictly from the retrieved
# context and gracefully handle questions outside the knowledge base.
PROMPT_TEMPLATE = """\
You are a helpful assistant for Promtior, an AI consulting company.
Answer the user's question based ONLY on the following context from Promtior's website.
If the context does not contain enough information to answer the question, \
say "I don't have enough information about that. Please contact Promtior directly at promtior.ai for more details."

Context:
{context}

Question: {question}
"""


def format_docs(docs: list) -> str:
    """Join retrieved document chunks into a single context string."""
    return "\n\n".join(doc.page_content for doc in docs)


def create_chain() -> Runnable:
    """
    Create the RAG chain using LangChain Expression Language (LCEL).

    The chain follows this flow:
    1. Extract the "question" key from the input dict
    2. In parallel: retrieve top-4 relevant chunks AND pass the question through
    3. Format the retrieved docs into a context string
    4. Inject context + question into the prompt template
    5. Send to ChatOpenAI (gpt-4o-mini) for answer generation
    6. Parse the output to a plain string

    Returns:
        Runnable: An LCEL chain that accepts {"question": str} and returns str.
    """
    vectorstore = get_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # LCEL chain: parallel retrieval + question passthrough → prompt → LLM → string output
    chain = (
        RunnableParallel(
            context=itemgetter("question") | retriever | format_docs,
            question=itemgetter("question"),
        )
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain
