# Multi-Agent AI Research Assistant

A Python research assistant that indexes uploaded academic documents, retrieves evidence with vector search, and runs a LangGraph workflow with planner, researcher, writer and critic stages.

## Architecture
- Frontend: Streamlit
- Backend: FastAPI
- Agent orchestration: LangGraph
- RAG: document extraction → chunking → embeddings → PostgreSQL/pgvector retrieval → grounded synthesis
- Database: PostgreSQL 16 + pgvector
- Models: OpenAI-compatible embeddings and chat-completion endpoints

## Requirements
Python 3.11+, Docker Desktop, and an API key for an OpenAI-compatible provider.

## Setup (Windows PowerShell)
1. Start database from project root:
   ```powershell
   docker compose up -d
   ```
2. Configure backend:
   ```powershell
   cd backend
   copy .env.example .env
   # Edit .env and set OPENAI_API_KEY
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
3. Open a second terminal:
   ```powershell
   cd frontend
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Open http://localhost:8501. API docs are at http://localhost:8000/docs.

## Supported documents
PDF, DOCX, TXT and Markdown. Scanned PDFs may need OCR, which is not included.

## API
- `GET /api/health`
- `GET /api/documents`
- `POST /api/documents` multipart field `file`
- `POST /api/research` JSON: `{"question":"...","max_sources":6}`

## Important notes
- This project uses an actual LangGraph state graph with sequential planner, researcher, writer and critic nodes. It is a controlled agent workflow, not an unrestricted autonomous agent.
- RAG searches only documents uploaded to this application's library. It does not browse the public web.
- The critic provides an additional review, not a guarantee of factual correctness. Validate citations against the original papers.
- API calls may incur provider charges. Do not upload copyrighted, confidential or personal documents unless permitted.
- This is an educational portfolio starter, not production-ready. Add authentication, tenant isolation, upload limits, malware scanning, rate limiting, observability, deletion controls and security review before deployment.
- Source code has not been run or integration-tested in your local environment.
