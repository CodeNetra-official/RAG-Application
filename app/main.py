from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.rag_pipeline import ask_question, rag_pipeline


app = FastAPI(title="RAG Document Text Extraction")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="frontend"), name="static")


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return FileResponse("frontend/index.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "documents": rag_pipeline["document_count"],
        "chunks": rag_pipeline["chunk_count"],
    }


@app.post("/api/ask")
def ask(request: QuestionRequest):
    return ask_question(request.question)
