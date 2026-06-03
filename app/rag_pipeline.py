from pathlib import Path

from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings


def load_documents():
    loader = DirectoryLoader(
        settings.docs_path,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    return loader.load()


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    return splitter.split_documents(documents)


def create_vector_store(chunks):
    embeddings = OpenAIEmbeddings(
        model=settings.openai_embedding_model,
        api_key=settings.openai_api_key,
    )
    return FAISS.from_documents(chunks, embeddings)


def build_rag_chain(vector_store):
    retriever = vector_store.as_retriever(
        search_kwargs={"k": settings.top_k},
    )

    prompt = ChatPromptTemplate.from_template(
        """
You are a helpful assistant for document question answering.
Answer the question using only the context below.
If the answer is not in the context, say "I could not find that in the documents."

Context:
{context}

Question:
{input}
"""
    )

    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )

    document_chain = create_stuff_documents_chain(llm, prompt)
    return create_retrieval_chain(retriever, document_chain)


def build_pipeline():
    if not settings.openai_api_key:
        raise ValueError("Please set OPENAI_API_KEY in your .env file.")

    documents = load_documents()

    if not documents:
        docs_folder = Path(settings.docs_path).resolve()
        raise ValueError(f"No .txt files found in {docs_folder}")

    chunks = split_documents(documents)
    vector_store = create_vector_store(chunks)
    chain = build_rag_chain(vector_store)

    return {
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "chain": chain,
    }


rag_pipeline = build_pipeline()


def ask_question(question: str):
    result = rag_pipeline["chain"].invoke({"input": question})
    source_documents = result.get("context", [])

    sources = []
    for document in source_documents:
        sources.append(
            {
                "source": document.metadata.get("source", "unknown"),
                "content": document.page_content,
            }
        )

    return {
        "answer": result["answer"],
        "sources": sources,
    }
