from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from docx import Document
from io import BytesIO
from sqlalchemy import text
from .database import init_db, engine
from .schemas import ResearchRequest, ResearchResponse
from .rag import index_document
from .agents import run_research

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Multi-Agent AI Research Assistant", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

def extract_text(filename: str, raw: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        doc = Document(BytesIO(raw))
        return "\n".join(p.text for p in doc.paragraphs)
    if suffix in {".txt", ".md"}:
        return raw.decode("utf-8", errors="replace")
    raise ValueError("Supported formats: PDF, DOCX, TXT, MD.")

@app.get("/api/health")
def health():
    return {"status":"ok","service":"research-assistant"}

@app.get("/api/documents")
def documents():
    with engine.begin() as conn:
        rows = conn.execute(text("SELECT id, filename, created_at FROM research_documents ORDER BY created_at DESC")).mappings().all()
    return [dict(row) for row in rows]

@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...)):
    try:
        raw = await file.read()
        content = extract_text(file.filename or "uploaded-file", raw)
        return index_document(file.filename or "uploaded-file", content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/research", response_model=ResearchResponse)
def research(request: ResearchRequest):
    try:
        return run_research(request.question, request.max_sources)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
