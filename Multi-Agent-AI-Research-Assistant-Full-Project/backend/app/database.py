from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from pgvector.sqlalchemy import Vector
from .config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS research_documents (
          id BIGSERIAL PRIMARY KEY, filename TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT NOW()
        )"""))
        conn.execute(text(f"""
        CREATE TABLE IF NOT EXISTS research_chunks (
          id BIGSERIAL PRIMARY KEY, document_id BIGINT REFERENCES research_documents(id) ON DELETE CASCADE,
          chunk_text TEXT NOT NULL, embedding vector({settings.embedding_dimensions}) NOT NULL
        )"""))
