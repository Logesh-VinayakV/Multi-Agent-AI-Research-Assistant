from openai import OpenAI
from sqlalchemy import text
from .config import settings
from .database import engine

def client():
    if not settings.openai_api_key:
        raise RuntimeError("Set OPENAI_API_KEY in backend/.env before using AI features.")
    return OpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)

def embed_text(value: str) -> list[float]:
    result = client().embeddings.create(model=settings.embedding_model, input=value)
    return result.data[0].embedding

def split_text(text_value: str, size: int = 1100, overlap: int = 160) -> list[str]:
    cleaned = " ".join(text_value.split())
    if not cleaned:
        return []
    chunks, start = [], 0
    while start < len(cleaned):
        chunks.append(cleaned[start:start + size])
        if start + size >= len(cleaned):
            break
        start += size - overlap
    return chunks

def index_document(filename: str, content: str) -> dict:
    chunks = split_text(content)
    if not chunks:
        raise ValueError("No readable text found in uploaded document.")
    vectors = [embed_text(chunk) for chunk in chunks]
    with engine.begin() as conn:
        doc_id = conn.execute(
            text("INSERT INTO research_documents(filename) VALUES (:name) RETURNING id"),
            {"name": filename}
        ).scalar_one()
        for chunk, vector in zip(chunks, vectors):
            vector_literal = "[" + ",".join(map(str, vector)) + "]"
            conn.execute(text("""
                INSERT INTO research_chunks(document_id, chunk_text, embedding)
                VALUES (:doc_id, :chunk, CAST(:embedding AS vector))
            """), {"doc_id": doc_id, "chunk": chunk, "embedding": vector_literal})
    return {"document_id": doc_id, "filename": filename, "chunks_created": len(chunks)}

def retrieve(question: str, limit: int = 6) -> list[dict]:
    vector = embed_text(question)
    literal = "[" + ",".join(map(str, vector)) + "]"
    with engine.begin() as conn:
        rows = conn.execute(text("""
          SELECT d.filename, c.chunk_text, 1 - (c.embedding <=> CAST(:embedding AS vector)) AS score
          FROM research_chunks c JOIN research_documents d ON d.id=c.document_id
          ORDER BY c.embedding <=> CAST(:embedding AS vector) LIMIT :limit
        """), {"embedding": literal, "limit": limit}).mappings().all()
    return [dict(row) for row in rows]

def chat(system: str, prompt: str) -> str:
    response = client().chat.completions.create(
        model=settings.chat_model, temperature=0.2,
        messages=[{"role":"system","content":system},{"role":"user","content":prompt}]
    )
    return response.choices[0].message.content or ""
