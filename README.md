# AI-Based Contract Analysis and Comparison System

An AI-powered system that ingests PDF/JSON contracts, extracts and classifies clauses, performs semantic version comparison, enables natural-language Q&A, proactively detects risks, manages contract lifecycles, and visualizes contract evolution.

## Architecture

- **Frontend**: React 18 + Vite + TypeScript (port 5173)
- **Backend**: FastAPI + Python 3.11+ (port 8000)
- **Database**: SQLite (authoritative store)
- **Vector Search**: ChromaDB (derived index)
- **LLM**: OpenAI / Anthropic (configurable)
- **Embeddings**: Legal-BERT (`nlpaueb/legal-bert-base-uncased`)

## Quick Start

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env       # Edit with your API keys
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Security Notice

> **Prototype only.** This system is designed for local development with synthetic data.
> Do not use with real contracts without implementing production security hardening
> documented in `docs/security_hardening.md`.

## License

MIT
