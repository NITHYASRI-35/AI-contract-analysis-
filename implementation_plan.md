# AI-Based Contract Analysis and Comparison System — Implementation Plan (v2)

## Overview

Build a full-stack AI-powered system that ingests PDF/JSON contracts, extracts and classifies clauses, performs semantic version comparison, enables natural-language Q&A over the corpus, proactively detects risks, manages contract lifecycles, and visualizes contract evolution — all with honest security scoping and full explainability.

> [!NOTE]
> **v2 Revision**: This plan addresses [10 architectural flaws](file:///C:/Users/Adhi/.gemini/antigravity-ide/brain/64ba6b36-32d7-44cc-91c3-d798c9b8c1fd/implementation_plan.md) identified in the initial design review. Each fix is marked with a 🔧 icon where it changed the original plan.

---

## Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| **Frontend** | React 18 + Vite + TypeScript | Fast dev server, type safety, modern tooling |
| **Styling** | Vanilla CSS (design-system tokens) | Premium dark theme with glassmorphism |
| **Visualization** | D3.js (custom timeline) + Recharts (dashboards) | D3 for interactive contract evolution; Recharts for risk/stats |
| **Backend API** | FastAPI (Python 3.11+) | Native async, Pydantic validation, rich AI/ML ecosystem |
| **PDF Extraction** | PyMuPDF (`pymupdf4llm`) + Tesseract OCR | Fast, layout-aware markdown output; OCR fallback for scanned docs |
| **Table Extraction** | Camelot / pdfplumber | Structured table extraction preserving row-column relationships |
| **NLP Pipeline** | spaCy 3.7+ (custom Legal NER) | Clause boundary detection, entity recognition, sentence segmentation |
| 🔧 **Embeddings** | `sentence-transformers` with **`nlpaueb/legal-bert-base-uncased`** as default | Legal-domain embeddings that understand obligation direction, negation, and legal vocabulary. General-purpose MiniLM available as fallback only |
| 🔧 **Vector Store** | ChromaDB (local, file-backed) — **derived index only** | Similarity search accelerator, rebuildable from the authoritative database at any time |
| 🔧 **Database** | SQLite (prototype) — **authoritative data store** | Source of truth for all contracts, clauses, lineages, classifications, metadata, audit logs, and lifecycle data |
| **LLM Orchestration** | LangChain + OpenAI / Anthropic API (configurable) | RAG pipeline, structured extraction, conversational Q&A |
| **Diff Engine** | `difflib` + custom semantic filter | Text-level diff with cosmetic-vs-substantive classification |
| **Auth (prototype)** | Simple API-key / session token | Placeholder for production RBAC |

---

## Architectural Fixes Summary

| # | Flaw | Fix Applied |
|---|------|-------------|
| 1 | General-purpose embeddings for legal text | 🔧 Default to `legal-bert-base-uncased`; MiniLM as configurable fallback |
| 2 | Vector store as primary data store | 🔧 SQLite is authoritative; ChromaDB is a derived, rebuildable index |
| 3 | No persistent clause identity across versions | 🔧 `clause_lineage` table with stable UUIDs, alignment-based lineage linking |
| 4 | No source verification of LLM extractions | 🔧 Post-extraction source verification step with fuzzy text matching |
| 5 | Legal text normalization underspecified | 🔧 Explicit `legal_canonicalizer.py` module with defined rules |
| 6 | RAG ignores document hierarchy/precedence | 🔧 Hierarchy metadata + precedence-aware retrieval with amendment override logic |
| 7 | Cross-document references not resolved | 🔧 Structured reference graph + query-time reference traversal |
| 8 | Uncalibrated confidence scores | 🔧 Three-tier calibration (High/Medium/Low) with visual indicators |
| 9 | Security is documentation, not implementation | 🔧 Honest scoping: local-only + .env + synthetic data; production hardening documented only |
| 10 | Tests don't cover failure modes | 🔧 Negative tests, boundary cases, hallucination detection, retrieval precision measurement |

---

## User Review Required

> [!IMPORTANT]
> **LLM Provider**: The plan defaults to OpenAI API calls (GPT-4o) with configurable provider switching. Do you want a local Ollama/LM Studio integration from the start, or add it later?

> [!IMPORTANT]
> **Sample Data**: I will generate 4 synthetic contracts × 3 versions = 12 documents, including one scanned PDF for OCR testing. Each comes with a ground-truth manifest of known changes. Acceptable?

---

## Open Questions

1. **API Keys**: Do you already have an OpenAI or Anthropic API key, or should the system work in a "demo mode" with mock LLM responses?
2. **Port Preferences**: Any preferred ports? (default: frontend on 5173, backend on 8000)
3. **Branding**: Any specific color palette, or should I design a premium legal-tech dark theme?

---

## Project Structure

```
INTERN - PROJECT/
├── frontend/                        # React + Vite + TypeScript
│   ├── public/
│   ├── src/
│   │   ├── assets/                  # Fonts, icons, generated images
│   │   ├── components/
│   │   │   ├── common/              # Button, Card, Modal, Badge, Spinner, etc.
│   │   │   ├── upload/              # DocumentUploader, ProcessingStatus, OCRConfidence
│   │   │   ├── comparison/          # DiffViewer, SideBySide, ClauseCard, FavorabilityBadge
│   │   │   ├── chat/                # ChatInterface, MessageBubble, SourceCitation, SuggestionChips
│   │   │   ├── timeline/            # TimelineCanvas (D3), VersionNode, ChangeMarker, FilterControls
│   │   │   ├── risk/                # RiskDashboard, AlertCard, RiskGauge, TrendChart
│   │   │   ├── lifecycle/           # ExpiryCalendar, DateCard, AlertBanner, CountdownTimer
│   │   │   └── confidence/          # 🔧 ConfidenceBadge (green/amber/red), VerificationStatus
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Upload.tsx
│   │   │   ├── Analysis.tsx
│   │   │   ├── Compare.tsx
│   │   │   ├── Chat.tsx
│   │   │   ├── Timeline.tsx
│   │   │   ├── Risks.tsx
│   │   │   └── Settings.tsx
│   │   ├── hooks/                   # Custom React hooks (useContracts, useChat, etc.)
│   │   ├── services/                # API client layer
│   │   ├── store/                   # State management (Zustand)
│   │   ├── types/                   # TypeScript interfaces
│   │   ├── utils/                   # Helpers, formatters
│   │   ├── styles/
│   │   │   ├── index.css            # Global tokens, reset, utilities
│   │   │   ├── components.css       # Component-specific styles
│   │   │   └── pages.css            # Page-level layouts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app, CORS, lifespan
│   │   ├── config.py                # Pydantic BaseSettings from .env
│   │   ├── models/                  # Pydantic request/response schemas
│   │   │   ├── contract.py          # Contract, Clause, Version schemas
│   │   │   ├── comparison.py        # Diff, Change, Favorability schemas
│   │   │   ├── query.py             # Query, Response, Citation schemas
│   │   │   ├── risk.py              # Risk, Alert, Score schemas
│   │   │   └── lifecycle.py         # Date, Renewal, Expiry schemas
│   │   ├── services/                # Core business logic
│   │   │   ├── ingestion.py         # PDF/JSON processing pipeline
│   │   │   ├── ocr.py               # Tesseract OCR integration
│   │   │   ├── table_extractor.py   # Camelot/pdfplumber table extraction
│   │   │   ├── clause_extractor.py  # spaCy + LLM clause classification
│   │   │   ├── source_verifier.py   # 🔧 Post-extraction source text verification
│   │   │   ├── legal_canonicalizer.py # 🔧 Legal text normalization rules
│   │   │   ├── embeddings.py        # 🔧 Legal-BERT embedding service
│   │   │   ├── comparison.py        # Semantic diff engine
│   │   │   ├── clause_linker.py     # 🔧 Cross-version clause lineage alignment
│   │   │   ├── query_engine.py      # 🔧 Hierarchy-aware RAG pipeline
│   │   │   ├── reference_resolver.py # 🔧 Cross-document reference traversal
│   │   │   ├── risk_detector.py     # Rule-based + anomaly risk detection
│   │   │   ├── lifecycle.py         # Date extraction, renewal logic
│   │   │   └── confidence.py        # 🔧 Calibrated confidence scoring
│   │   ├── db/
│   │   │   ├── database.py          # 🔧 SQLite as authoritative store, init + migrations
│   │   │   ├── vector_store.py      # 🔧 ChromaDB as derived index, rebuild capability
│   │   │   └── models.py            # SQLAlchemy ORM models
│   │   ├── api/                     # API route handlers
│   │   │   ├── contracts.py
│   │   │   ├── analysis.py
│   │   │   ├── comparison.py
│   │   │   ├── chat.py
│   │   │   ├── risks.py
│   │   │   ├── lifecycle.py
│   │   │   ├── timeline.py
│   │   │   └── audit.py
│   │   └── utils/
│   │       ├── text_processing.py
│   │       ├── legal_patterns.py    # Regex patterns for legal text
│   │       └── date_parser.py       # Custom date/duration parser
│   ├── tests/                       # 🔧 Comprehensive test suite
│   │   ├── test_ingestion.py
│   │   ├── test_clause_extraction.py
│   │   ├── test_source_verification.py   # 🔧 Hallucination detection tests
│   │   ├── test_canonicalization.py      # 🔧 Legal normalization correctness
│   │   ├── test_comparison.py
│   │   ├── test_comparison_negatives.py  # 🔧 False-positive tests
│   │   ├── test_clause_lineage.py        # 🔧 Cross-version identity tracking
│   │   ├── test_query_engine.py
│   │   ├── test_retrieval_precision.py   # 🔧 Retrieval accuracy vs answer quality
│   │   ├── test_reference_resolution.py  # 🔧 Cross-document traversal
│   │   ├── test_risk_detection.py
│   │   ├── test_lifecycle.py
│   │   ├── test_boundary_cases.py        # 🔧 Edge cases: empty, huge, identical, corrupt
│   │   └── conftest.py                   # Shared fixtures, sample data loaders
│   ├── data/
│   │   ├── samples/                # PDF and JSON sample contracts
│   │   └── ground_truth/           # 🔧 Expected results + known negatives + edge cases
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── docs/
│   ├── architecture.md
│   ├── security_hardening.md       # 🔧 Production security requirements (documented, not implemented)
│   └── api.md
├── .gitignore
└── README.md
```

---

## Database Schema (Authoritative Store) 🔧

The SQLite database is the **single source of truth**. ChromaDB is rebuilt from it.

```sql
-- Core entities
CREATE TABLE contracts (
    id              TEXT PRIMARY KEY,  -- UUID
    name            TEXT NOT NULL,
    file_path       TEXT NOT NULL,
    file_type       TEXT NOT NULL,     -- 'pdf', 'json'
    upload_date     TEXT NOT NULL,
    tenant_id       TEXT NOT NULL DEFAULT 'default',
    -- Document hierarchy
    parent_id       TEXT REFERENCES contracts(id),  -- 🔧 MSA → SOW relationship
    doc_type        TEXT NOT NULL DEFAULT 'standalone',  -- 'master', 'amendment', 'sow', 'addendum', 'standalone'
    precedence_order INTEGER DEFAULT 0  -- 🔧 Higher = takes precedence
);

CREATE TABLE contract_versions (
    id              TEXT PRIMARY KEY,
    contract_id     TEXT NOT NULL REFERENCES contracts(id),
    version_number  INTEGER NOT NULL,
    version_label   TEXT,              -- e.g., "v1", "Draft 3", "Final"
    effective_date  TEXT,
    raw_text        TEXT NOT NULL,     -- Full extracted text
    extraction_confidence REAL,
    ocr_used        BOOLEAN DEFAULT FALSE,
    created_at      TEXT NOT NULL
);

-- 🔧 Clause lineage — persistent identity across versions
CREATE TABLE clause_lineages (
    id              TEXT PRIMARY KEY,  -- Stable UUID across all versions
    contract_id     TEXT NOT NULL REFERENCES contracts(id),
    canonical_name  TEXT,              -- Human-readable: "Commission Rate", "SLA Threshold"
    category        TEXT NOT NULL,     -- 'commission', 'sla', 'termination', etc.
    first_seen_version TEXT NOT NULL REFERENCES contract_versions(id),
    last_seen_version  TEXT REFERENCES contract_versions(id),
    is_active       BOOLEAN DEFAULT TRUE
);

-- Extracted clauses — linked to both version and lineage
CREATE TABLE clauses (
    id              TEXT PRIMARY KEY,
    version_id      TEXT NOT NULL REFERENCES contract_versions(id),
    lineage_id      TEXT REFERENCES clause_lineages(id),  -- 🔧 Links to persistent identity
    category        TEXT NOT NULL,
    subcategory     TEXT,
    section_number  TEXT,              -- e.g., "3.2(a)(i)"
    title           TEXT,
    content         TEXT NOT NULL,     -- Raw extracted text
    canonical_content TEXT,            -- 🔧 After legal canonicalization
    page_number     INTEGER,
    start_char      INTEGER,          -- Character offset in source text
    end_char        INTEGER,
    -- 🔧 Calibrated confidence
    extraction_confidence REAL,        -- Raw LLM/model confidence
    source_verified BOOLEAN DEFAULT FALSE,  -- 🔧 Did fuzzy match confirm it?
    verification_score REAL,           -- 🔧 Fuzzy match score against source
    confidence_tier TEXT DEFAULT 'medium',  -- 🔧 'high', 'medium', 'low'
    is_boilerplate  BOOLEAN DEFAULT FALSE,
    created_at      TEXT NOT NULL
);

-- 🔧 Cross-document references (structured, not just displayed)
CREATE TABLE clause_references (
    id              TEXT PRIMARY KEY,
    source_clause_id TEXT NOT NULL REFERENCES clauses(id),
    target_type     TEXT NOT NULL,     -- 'internal_section', 'external_document', 'schedule', 'amendment'
    target_ref_text TEXT NOT NULL,     -- Raw reference text: "Section 4.1", "Schedule A"
    resolved_clause_id TEXT REFERENCES clauses(id),  -- 🔧 Resolved target (if found)
    resolved        BOOLEAN DEFAULT FALSE
);

-- Named entities extracted from clauses
CREATE TABLE entities (
    id              TEXT PRIMARY KEY,
    clause_id       TEXT NOT NULL REFERENCES clauses(id),
    entity_type     TEXT NOT NULL,     -- 'party', 'date', 'amount', 'percentage', 'duration'
    value           TEXT NOT NULL,
    normalized_value TEXT,             -- 🔧 After canonicalization
    start_char      INTEGER,
    end_char        INTEGER
);

-- Version comparison results
CREATE TABLE comparisons (
    id              TEXT PRIMARY KEY,
    version_a_id    TEXT NOT NULL REFERENCES contract_versions(id),
    version_b_id    TEXT NOT NULL REFERENCES contract_versions(id),
    created_at      TEXT NOT NULL
);

CREATE TABLE changes (
    id              TEXT PRIMARY KEY,
    comparison_id   TEXT NOT NULL REFERENCES comparisons(id),
    lineage_id      TEXT REFERENCES clause_lineages(id),  -- 🔧 Which clause changed
    change_type     TEXT NOT NULL,     -- 'addition', 'deletion', 'modification', 'reversion', 'relocation'
    is_substantive  BOOLEAN NOT NULL,
    significance_score REAL,
    favorability    TEXT,              -- 'party_a', 'party_b', 'neutral', 'unknown'
    old_text        TEXT,
    new_text        TEXT,
    old_canonical   TEXT,              -- 🔧 Canonicalized for comparison
    new_canonical   TEXT,
    diff_html       TEXT,              -- Pre-rendered diff markup
    explanation     TEXT
);

-- Risk detection results
CREATE TABLE risks (
    id              TEXT PRIMARY KEY,
    version_id      TEXT NOT NULL REFERENCES contract_versions(id),
    clause_id       TEXT REFERENCES clauses(id),
    risk_type       TEXT NOT NULL,
    severity        TEXT NOT NULL,     -- 'critical', 'high', 'medium', 'low'
    description     TEXT NOT NULL,
    source_text     TEXT,
    confidence_tier TEXT DEFAULT 'medium',
    created_at      TEXT NOT NULL
);

-- Lifecycle dates
CREATE TABLE lifecycle_dates (
    id              TEXT PRIMARY KEY,
    version_id      TEXT NOT NULL REFERENCES contract_versions(id),
    clause_id       TEXT REFERENCES clauses(id),
    date_type       TEXT NOT NULL,     -- 'effective', 'execution', 'commencement', 'expiry', 'renewal_deadline', 'notice_deadline'
    date_value      TEXT,
    is_conditional  BOOLEAN DEFAULT FALSE,
    condition_text  TEXT,
    auto_renewal    BOOLEAN DEFAULT FALSE,
    renewal_period  TEXT,
    notice_period   TEXT
);

-- 🔧 Audit log (prototype-grade — not tamper-proof)
CREATE TABLE audit_log (
    id              TEXT PRIMARY KEY,
    timestamp       TEXT NOT NULL,
    action          TEXT NOT NULL,     -- 'upload', 'extract', 'compare', 'query', 'export', 'correct'
    resource_type   TEXT,
    resource_id     TEXT,
    details         TEXT,              -- JSON blob
    tenant_id       TEXT NOT NULL DEFAULT 'default'
);

-- User corrections (feedback loop)
CREATE TABLE corrections (
    id              TEXT PRIMARY KEY,
    clause_id       TEXT NOT NULL REFERENCES clauses(id),
    field           TEXT NOT NULL,     -- 'category', 'content', 'entity_value', etc.
    original_value  TEXT,
    corrected_value TEXT,
    corrected_at    TEXT NOT NULL
);
```

### ChromaDB as Derived Index 🔧

ChromaDB stores embeddings of `clauses.canonical_content` with metadata from the database. It is **never the authoritative source**:

```python
# Rebuild ChromaDB from SQLite at any time
async def rebuild_vector_index(db: Session, chroma: ChromaDB):
    """Wipe and rebuild the entire vector index from the authoritative database."""
    chroma.delete_collection("clauses")
    collection = chroma.create_collection("clauses")

    clauses = db.query(Clause).filter(Clause.confidence_tier != 'low').all()
    for clause in clauses:
        collection.add(
            ids=[clause.id],
            documents=[clause.canonical_content or clause.content],
            metadatas=[{
                "version_id": clause.version_id,
                "lineage_id": clause.lineage_id,
                "category": clause.category,
                "contract_id": clause.version.contract_id,
                "doc_type": clause.version.contract.doc_type,
                "precedence_order": clause.version.contract.precedence_order,
                "section_number": clause.section_number,
                "is_boilerplate": clause.is_boilerplate,
                "confidence_tier": clause.confidence_tier,
            }]
        )
```

---

## Proposed Changes — Phased Implementation

---

### Phase 1: Project Scaffolding & Design System

#### [NEW] Root project files
- `README.md` — project overview, setup instructions, security disclaimer
- `.gitignore` — Python, Node, IDE, env files, SQLite databases

#### [NEW] Frontend scaffold (`frontend/`)
- Initialize with `npx create-vite@latest ./ --template react-ts`
- Install dependencies: `react-router-dom`, `zustand`, `d3`, `recharts`, `lucide-react`, `react-markdown`
- Create the full CSS design system in `src/styles/index.css`:
  - Dark theme tokens (HSL palette: deep navy `hsl(222, 47%, 8%)` background, electric blue `hsl(217, 91%, 60%)` primary, warm amber `hsl(38, 92%, 50%)` warnings, emerald `hsl(152, 69%, 45%)` success)
  - Glassmorphism card system: `backdrop-filter: blur(12px)` with `rgba(255,255,255,0.04)` backgrounds
  - Typography scale using Inter (Google Fonts) — 8 size steps from `--fs-xs` to `--fs-4xl`
  - Smooth transitions: `--transition-fast: 150ms ease`, `--transition-base: 250ms ease`
  - Micro-animation utilities: fade-in, slide-up, pulse, shimmer (for loading skeletons)
  - Responsive grid with CSS custom properties for breakpoints
  - 🔧 Confidence badge styles: `.confidence-high` (green), `.confidence-medium` (amber), `.confidence-low` (red)
- Create page layout shell: sidebar nav + main content area + header

#### [NEW] Backend scaffold (`backend/`)
- `requirements.txt` with all dependencies
- FastAPI app skeleton with CORS, health endpoint, lifespan handler
- Pydantic `config.py` loading from `.env`:
  - `LLM_PROVIDER` (openai / anthropic / mock)
  - `LLM_API_KEY`
  - `EMBEDDING_MODEL` (default: `nlpaueb/legal-bert-base-uncased`) 🔧
  - `DATABASE_URL` (default: `sqlite:///./data/contracts.db`)
  - `CHROMA_PERSIST_DIR`
- 🔧 SQLite database initialization with full schema above
- 🔧 ChromaDB initialization as derived index with rebuild endpoint

---

### Phase 2: Document Ingestion Pipeline

#### [NEW] `backend/app/services/ingestion.py`
- Multi-format router: detect PDF vs JSON input
- PDF text extraction via PyMuPDF → Markdown output (preserving headings, lists, tables)
- Layout-aware processing: strip headers/footers/page numbers/watermarks using positional heuristics
- Text normalization: dehyphenation, whitespace cleanup, encoding fixes, sentence boundary repair
- Structural parsing: detect section/subsection numbering (regex patterns for `1.`, `1.1`, `(a)`, `(i)` etc.)
- 🔧 Store full extracted text in `contract_versions.raw_text` (SQLite — authoritative)
- Quality metrics: extraction confidence score, character count, structure detection stats

#### [NEW] `backend/app/services/ocr.py`
- Tesseract OCR integration for scanned PDFs
- OCR quality assessment: confidence per page, overall document score
- Fallback pipeline: try text extraction first → OCR if text yield < threshold (e.g., < 100 chars/page)

#### [NEW] `backend/app/services/table_extractor.py`
- Table detection using Camelot (lattice + stream modes)
- Structured output preserving row-column relationships
- Cell context extraction (headers, merged cells)
- Tables converted to markdown for embedding in clause text

#### [NEW] `frontend/src/pages/Upload.tsx` + upload components
- Drag-and-drop upload zone with file type validation (PDF, JSON)
- Multi-file upload with version assignment UI
- 🔧 Document relationship selector: "Is this an amendment to...", "This is a SOW under..."
- Upload progress indicator with animated pipeline stages
- Processing status display (extraction → normalization → structuring → indexing)
- OCR confidence indicator with per-page breakdown
- Extracted text preview with section hierarchy tree

---

### Phase 3: Legal Text Canonicalization 🔧 (New Phase)

#### [NEW] `backend/app/services/legal_canonicalizer.py`

This module runs **before** both embedding generation and diff comparison. It produces a `canonical_content` for every clause, enabling meaningful comparison.

**Canonicalization Rules:**

```python
class LegalCanonicalizer:
    """
    Transforms legal text into a canonical form for comparison.
    The original text is always preserved — canonicalization is stored separately.
    """

    # 1. Number normalization
    WORD_TO_DIGIT = {
        "one": "1", "two": "2", "three": "3", ..., "ninety": "90",
        "thirty (30)": "30", "sixty (60)": "60",  # Parenthetical echoes
    }

    # 2. Legal synonym groups — terms within a group are equivalent
    OBLIGATION_SYNONYMS = {
        "shall": "SHALL",  # Canonical form
        "will": "SHALL",
        "must": "SHALL",
        "agrees to": "SHALL",
        "is required to": "SHALL",
        "undertakes to": "SHALL",
    }

    PERMISSION_SYNONYMS = {
        "may": "MAY",
        "is entitled to": "MAY",
        "has the right to": "MAY",
        "is permitted to": "MAY",
    }

    PAYMENT_SYNONYMS = {
        "fee": "PAYMENT",
        "commission": "PAYMENT",
        "remuneration": "PAYMENT",
        "consideration": "PAYMENT",
        "payout": "PAYMENT",
        "compensation": "PAYMENT",
    }

    # 3. Date format normalization
    # "January 1, 2024" → "2024-01-01"
    # "1st day of January, 2024" → "2024-01-01"

    # 4. Legal filler phrases (removed during canonicalization, kept in original)
    FILLER_PHRASES = [
        "notwithstanding anything to the contrary contained herein",
        "for the avoidance of doubt",
        "without limiting the generality of the foregoing",
        "subject to applicable law",
    ]

    # 5. Defined term resolution
    # If the contract defines "Company" as "Acme Corp", the canonical form
    # replaces "Company" with the actual entity name for comparison purposes

    def canonicalize(self, text: str, definitions: dict) -> str:
        """Returns canonicalized text. Original is never modified."""
        ...

    def are_semantically_equivalent(self, text_a: str, text_b: str) -> bool:
        """Returns True if two texts are equivalent after canonicalization."""
        canonical_a = self.canonicalize(text_a)
        canonical_b = self.canonicalize(text_b)
        return canonical_a == canonical_b
```

> [!IMPORTANT]
> **Critical distinction preserved:** Canonicalization treats "shall" and "may" as DIFFERENT canonical forms (`SHALL` vs `MAY`). This ensures that "Company shall indemnify" → "Company may indemnify" is correctly flagged as a substantive change, while "Company shall indemnify" → "Company will indemnify" is correctly suppressed as cosmetic.

---

### Phase 4: Clause Extraction & Classification

#### [NEW] `backend/app/services/clause_extractor.py`
- Clause boundary detection using section numbering + NLP sentence segmentation
- Classification into categories: Commission/Payment, SLA, Licensing, Termination, Confidentiality, Indemnification, Non-Compete, Data Protection, Governing Law, Dispute Resolution, General/Boilerplate
- LLM-based extraction with structured JSON output (Pydantic schema validation)
- 🔧 **Every extraction immediately passed to source_verifier.py** (see below)
- Cross-reference detection: regex patterns for `Section \d+\.\d+`, `Schedule [A-Z]`, `as defined in...`
- 🔧 Cross-references stored as structured records in `clause_references` table (not just displayed)
- Named entity extraction: parties, dates, monetary amounts, percentages, durations
- Boilerplate identification using template matching and semantic similarity to known boilerplate
- 🔧 Apply `legal_canonicalizer` to produce `canonical_content` for each clause

#### [NEW] `backend/app/services/source_verifier.py` 🔧

Post-extraction verification that prevents hallucinated extractions:

```python
class SourceVerifier:
    """
    Verifies that every LLM-extracted value actually exists in the source text.
    This is the primary defense against hallucination.
    """

    def verify_clause(self, extracted: ExtractedClause, source_text: str) -> VerifiedClause:
        """
        For each extracted clause:
        1. Attempt exact substring match of extracted content in source_text
        2. If no exact match, try fuzzy matching (fuzz.partial_ratio)
        3. If fuzzy score > 80: mark as 'medium' confidence, record match location
        4. If fuzzy score <= 80: mark as 'low' confidence, flag for human review
        5. If exact match: mark as 'high' confidence, record exact char offsets
        """
        # Exact match
        idx = source_text.find(extracted.content)
        if idx >= 0:
            return VerifiedClause(
                ...extracted,
                source_verified=True,
                verification_score=1.0,
                confidence_tier='high',
                start_char=idx,
                end_char=idx + len(extracted.content),
            )

        # Fuzzy match
        ratio = fuzz.partial_ratio(extracted.content, source_text)
        if ratio > 80:
            best_match = find_best_fuzzy_span(extracted.content, source_text)
            return VerifiedClause(
                ...extracted,
                source_verified=True,
                verification_score=ratio / 100,
                confidence_tier='medium',
                start_char=best_match.start,
                end_char=best_match.end,
            )

        # Failed verification — possible hallucination
        return VerifiedClause(
            ...extracted,
            source_verified=False,
            verification_score=ratio / 100,
            confidence_tier='low',  # 🔧 Flagged regardless of LLM confidence
        )

    def verify_entity(self, entity_value: str, clause_text: str) -> float:
        """Verify that an extracted entity value appears in its parent clause."""
        ...
```

#### [NEW] `backend/app/services/embeddings.py` 🔧
- 🔧 Default model: `nlpaueb/legal-bert-base-uncased` (legal-domain embeddings)
- Configurable fallback to `all-MiniLM-L6-v2` via `EMBEDDING_MODEL` env var
- Embed `canonical_content` (not raw text) for better comparison alignment
- Store embeddings in ChromaDB with rich metadata from the database
- Batch embedding for efficiency
- Model loading with caching (singleton pattern)

#### [NEW] `frontend/src/pages/Analysis.tsx` + components
- Clause cards with category badges and 🔧 **calibrated confidence indicators** (green/amber/red dots, not raw percentages)
- 🔧 Low-confidence clauses visually distinguished: dashed border, amber warning icon, "Needs Review" badge
- Expandable clause detail with source text highlighting (scroll to exact location in original)
- Entity tag display (parties, dates, amounts) with 🔧 verification status
- Cross-reference link visualization (clickable links between related clauses)
- Boilerplate filter toggle
- 🔧 User correction interface: click to edit category, content, or flag as incorrect

---

### Phase 5: Clause Lineage & Version Comparison 🔧

#### [NEW] `backend/app/services/clause_linker.py` 🔧

Persistent clause identity across versions:

```python
class ClauseLinker:
    """
    Assigns stable lineage IDs to clauses across versions.
    When a new version is ingested, each clause is either:
    - Linked to an existing lineage (same clause, possibly modified)
    - Assigned a new lineage (novel clause)

    Linking uses a combination of:
    1. Section number matching (if renumbering is minor)
    2. Semantic similarity of canonical content (embedding cosine similarity)
    3. Category matching as a tiebreaker
    """

    SIMILARITY_THRESHOLD = 0.75  # Below this, it's a new clause

    def link_clauses(
        self,
        new_clauses: list[Clause],
        existing_lineages: list[ClauseLineage],
        previous_version_clauses: list[Clause],
    ) -> list[LinkedClause]:
        """
        For each clause in the new version:
        1. Compute similarity against all clauses in the previous version
        2. Build a cost matrix and solve optimal assignment (Hungarian algorithm)
        3. For matches above threshold: link to existing lineage
        4. For unmatched new clauses: create new lineage
        5. For unmatched old lineages: mark as 'removed in this version'
        """
        ...

    def detect_reversions(
        self,
        lineage_id: str,
        all_versions: list[Clause],
    ) -> list[Reversion]:
        """
        For a given lineage, check if the latest version's content
        matches an earlier version better than the immediately previous one.
        Uses canonical content comparison for deterministic matching.
        """
        ...
```

#### [NEW] `backend/app/services/comparison.py`
- 🔧 Uses `clause_linker` to first establish clause identity, then compare **within lineages**
- Text-level diff via `difflib.SequenceMatcher` on **canonical content** (not raw text)
- 🔧 Cosmetic change detection: if raw text differs but canonical text is identical → cosmetic
- 🔧 Substantive change detection: if canonical text differs → substantive, then assess significance
- Change categorization:
  - **Addition**: new lineage in newer version
  - **Deletion**: lineage present in older version, absent in newer
  - **Modification**: same lineage, different canonical content
  - **Reversion**: modification where new content matches an earlier version's content (deterministic via lineage history)
  - **Relocation**: same lineage + same canonical content, different section number
- Favorability assessment: rule-based heuristics (who gains/loses rights) + optional LLM analysis
- Missing clause detection: protective clauses in lineage marked active but absent in latest version
- Change significance scoring: financial materiality (percentage changes, amount changes), legal impact (obligation direction shifts)
- Side-by-side diff output with inline change markers

#### [NEW] `frontend/src/pages/Compare.tsx` + comparison components
- Version selector (dropdown or visual version list)
- 🔧 Clause lineage navigation: "Track this clause across all versions" button
- Side-by-side diff view with color-coded highlights:
  - Green: additions / favorable changes
  - Red: deletions / unfavorable changes
  - Blue: modifications
  - Purple: reversions (reverted to earlier version)
  - Gray: cosmetic/relocated (suppressed by default, toggleable)
- Change summary panel with categorized counts
- Clause-level navigation (jump to specific clause changes)
- Favorability direction indicators (← Party A | Neutral | Party B →)
- Filter by: change type, significance level, clause category, substantive-only toggle

---

### Phase 6: Natural Language Query Interface (RAG) 🔧

#### [NEW] `backend/app/services/query_engine.py` 🔧

Hierarchy-aware, reference-resolving RAG pipeline:

```python
class ContractQueryEngine:
    """
    RAG pipeline with three critical enhancements over naive retrieval:

    1. HIERARCHY AWARENESS: When retrieving clauses, respect document
       precedence. An amendment's clause overrides the base agreement's
       clause on the same subject.

    2. REFERENCE RESOLUTION: When retrieved context contains cross-references
       ("as defined in Section 4.1", "per Schedule A"), automatically
       resolve and include the referenced content.

    3. VERSION ORDERING: When answering temporal queries ("what's the current
       rate?"), prioritize the latest version. When answering historical
       queries ("was there ever..."), search all versions.
    """

    def retrieve(self, query: str, filters: QueryFilters) -> RetrievalResult:
        # Step 1: Classify query intent
        intent = self.classify_intent(query)
        # → single_lookup, cross_version, temporal, comparative, summarization

        # Step 2: Retrieve candidate chunks from ChromaDB
        candidates = self.vector_store.query(
            query_embedding,
            n_results=20,
            where=self._build_filters(intent, filters),
        )

        # Step 3: 🔧 Apply precedence rules
        # If multiple candidates match the same lineage from different doc_types,
        # keep only the highest-precedence version
        candidates = self._apply_precedence(candidates)
        # amendment > addendum > sow > master > standalone

        # Step 4: 🔧 Resolve cross-references in retrieved chunks
        candidates = self._resolve_references(candidates)
        # For each candidate that contains a reference to another clause,
        # fetch the referenced clause from the database and append it

        # Step 5: Re-rank by relevance
        candidates = self._rerank(candidates, query)

        # Step 6: Generate response with mandatory citation
        response = self.llm.generate(
            system_prompt=CITATION_SYSTEM_PROMPT,
            context=candidates,
            query=query,
            conversation_history=self.memory.get_history(),
        )

        return RetrievalResult(
            answer=response.text,
            citations=response.citations,  # doc, version, page, section, exact text
            confidence_tier=self._assess_answer_confidence(response, candidates),
        )

    def _apply_precedence(self, candidates):
        """
        🔧 If Amendment says commission is 12% and base MSA says 10%,
        the answer should be 12% — the amendment takes precedence.

        Group candidates by lineage_id. For each group, keep only the
        candidate from the document with the highest precedence_order.
        For same-type documents, keep the latest version.
        """
        ...

    def _resolve_references(self, candidates):
        """
        🔧 If a retrieved clause says "Payment terms as defined in SOW",
        fetch the relevant SOW's payment clause from the database and
        include it in the context.

        Uses the clause_references table for pre-resolved references.
        Falls back to semantic search for unresolved references.
        """
        ...
```

#### [NEW] `backend/app/services/reference_resolver.py` 🔧

Cross-document reference traversal:

```python
class ReferenceResolver:
    """
    Resolves references between clauses and across documents.

    Types of references:
    - Internal: "Section 4.1" within the same document
    - External: "as defined in the Master Agreement"
    - Schedule: "per Schedule A" or "Exhibit B"
    - Amendment: "as amended by Amendment 1"
    """

    def resolve_all_references(self, version_id: str) -> int:
        """
        After clause extraction, resolve all detected references.
        Returns count of successfully resolved references.

        Resolution strategy:
        1. Internal section refs: match by section number within same version
        2. Schedule/exhibit refs: match by title in related documents
        3. Cross-document refs: search linked documents (parent/child relationships)
        4. Unresolved refs: log for manual review
        """
        ...

    def get_referenced_content(self, clause_id: str) -> list[ReferencedClause]:
        """
        Given a clause, return all clauses it references (resolved).
        Used by the query engine to build complete context.
        """
        ...
```

#### [NEW] `frontend/src/pages/Chat.tsx` + chat components
- Chat-style interface with message bubbles (dark theme, glass cards)
- User input with suggestion chips:
  - "What changed in the latest version?"
  - "What is the commission rate?"
  - "Show me all termination clauses"
  - "Was the SLA ever below 99%?"
- AI response with inline source citations (clickable → jumps to source text viewer)
- 🔧 Confidence indicator on each answer
- 🔧 When an answer involves precedence resolution, show a note: "This answer reflects Amendment 2, which overrides the base agreement"
- Conversation history sidebar
- Loading state with streaming dots animation
- Source evidence panel: expandable drawer showing highlighted source text from original document

---

### Phase 7: Risk Detection & Alerting

#### [NEW] `backend/app/services/risk_detector.py`
- Rule-based pattern matching for high-risk clauses:
  - Unlimited liability: regex for "unlimited liability", absence of cap in indemnification clauses
  - Automatic renewal without opt-out: detected from lifecycle analysis
  - One-sided termination: only one party has termination rights
  - Broad indemnification: "indemnify and hold harmless" without scope limitation
  - Assignment without consent: "may assign without consent"
  - Disproportionate liquidated damages: numeric comparison against contract value
- 🔧 Novel clause detection using **lineage system**: clause with a new lineage_id in the latest version = novel
- Missing clause alerts: lineage marked `is_active=True` but no clause in latest version
- Favorability shift detection: aggregate change favorability across all changes in a comparison
- Cumulative risk scoring: weighted dimensions → overall score (0–100)
  - Financial risk weight: 0.35
  - Legal exposure weight: 0.30
  - Operational risk weight: 0.20
  - Compliance risk weight: 0.15
- Severity classification: Critical (80-100), High (60-79), Medium (40-59), Low (0-39)

#### [NEW] `frontend/src/pages/Risks.tsx` + risk components
- Risk dashboard with animated gauge (0-100 score, color gradient)
- Alert cards with severity badges (Critical=red pulse, High=red, Medium=amber, Low=blue)
- Each alert links to source clause with 🔧 calibrated confidence
- Filter by category, severity, clause type
- Risk trend chart across versions (Recharts line chart)
- 🔧 "Why is this risky?" expandable explanation with source text highlight

---

### Phase 8: Contract Lifecycle Management

#### [NEW] `backend/app/services/lifecycle.py`
- Multi-date extraction from clauses: Effective Date, Execution Date, Commencement Date, Expiry Date, Renewal Deadline, Notice Period Deadline
- 🔧 Source verification: every extracted date verified against source text
- Conditional duration evaluation ("whichever is earlier/later") using rule engine
- Automatic renewal detection and next-renewal computation based on notice period
- Termination-for-convenience flag: recognizes dynamic termination rights that make expiry fluid
- Proactive alert generation: 30/60/90 day windows before critical dates
- 🔧 Multi-document timeline integration: MSA dates vs SOW dates tracked independently but linked

#### [NEW] `frontend/src/components/lifecycle/` components
- Date cards with countdown timers (animated ring countdown)
- Expiry calendar view (month view with highlighted critical dates)
- Alert banners for approaching deadlines (slide-in animation)
- Renewal chain visualization: base agreement → renewals → current status

---

### Phase 9: Timeline Visualization

#### [NEW] `frontend/src/components/timeline/TimelineCanvas.tsx`

Custom D3.js interactive timeline — the showcase visualization:

- **Chronological axis**: horizontal timeline with version nodes as circles
- **Version nodes**: positioned by effective date, sized by change volume
- **Change markers**: vertical lines from each node, one per changed clause lineage
  - Color-coded by category:
    - Financial: `hsl(0, 70%, 55%)` (red) / `hsl(152, 69%, 45%)` (green)
    - Operational: `hsl(217, 91%, 60%)` (blue)
    - Legal: `hsl(280, 65%, 55%)` (purple)
    - Clerical: `hsl(220, 10%, 50%)` (gray)
  - Height proportional to change significance score
  - Opacity reflects confidence tier (🔧 low-confidence changes are translucent)
- **Drill-down interaction**: click a node → expand to show clause-level changes with inline diff
- 🔧 **Lineage tracking**: click a change marker → highlight that clause lineage across ALL versions (connected by a dashed line showing evolution)
- **Filter controls**: checkboxes for clause category, change type, severity, date range slider
- **Branching support**: alternative drafts shown as forked paths
- **Annotation overlay**: hover to see change summaries; click to see full diff
- **Zoom & pan**: D3 zoom behavior for navigating long histories
- **Export**: SVG export button for presentations

---

### Phase 10: Security, Dashboard & Polish

#### Security (Honest Scoping) 🔧

> [!IMPORTANT]
> **Prototype security posture**: The prototype is designed for **local-only use with synthetic data**. We implement the basics honestly and document what production would require — rather than building fake security that creates false confidence.

**Implemented in prototype:**
- All processing runs locally (no data leaves the machine except LLM API calls)
- API keys managed via `.env` (not hardcoded)
- Synthetic data only — no real contracts
- Basic tenant_id parameter on all database queries (structural foundation for future isolation)
- Simple audit logging to SQLite (not tamper-proof, but records all actions)
- Basic input sanitization: strip known prompt injection patterns before sending to LLM
- CORS configuration restricting origins

**Documented for production (in `docs/security_hardening.md`):**
- Multi-factor authentication and RBAC
- Cryptographic tenant isolation
- TLS 1.3, AES-256 encryption at rest
- Tenant-specific encryption keys
- PII redaction using NER models (not regex — 🔧 acknowledging regex is insufficient)
- Tamper-evident audit logs
- Prompt injection defense with layered system prompts
- GDPR/CCPA compliance framework
- Air-gapped deployment architecture
- Software Bill of Materials

#### Dashboard

#### [NEW] `frontend/src/pages/Dashboard.tsx`
- Summary cards with animated counters: total contracts, active alerts, upcoming expiries, average risk score
- Recent activity feed (from audit log)
- Quick-action buttons (Upload, Compare, Chat) with hover animations
- Risk score overview chart (Recharts radial bar)
- Contract portfolio cards with status badges
- Upcoming expiry list with countdown indicators

#### Final Polish (All Pages)
- Micro-animations: button ripples, card hover lifts, page transitions
- Loading skeletons (shimmer animation) for all async data
- Error states with retry actions and helpful messages
- Empty states with illustrations and action prompts
- Responsive layout verification (desktop-first, tablet-friendly)
- Keyboard navigation basics (tab order, Enter activation)
- Toast notifications for async operations (upload complete, comparison ready)

---

## Confidence Scoring System 🔧

Three-tier calibration with clear definitions and visual indicators:

| Tier | Score Range | Visual | Meaning | When Applied |
|------|-------------|--------|---------|--------------|
| **High** | 85–100% | 🟢 Green dot | Value verified via exact match in source text | Exact substring found at specific location |
| **Medium** | 50–84% | 🟡 Amber dot | Extraction succeeded but source match is fuzzy | Fuzzy match > 80%, or LLM confident but no exact match |
| **Low** | 0–49% | 🔴 Red dot + "Needs Review" badge | Possible hallucination or poor extraction | Source verification failed, OCR quality low, or conflicting extractions |

**Rules:**
- 🔧 LLM self-reported confidence is **never used directly**. It is one input to the calibration, but source verification score always dominates.
- Low-confidence extractions are stored but excluded from ChromaDB (won't appear in search results) until reviewed.
- Low-confidence items are visually prominent (dashed borders, warning icons) — they demand attention, not hide.
- Raw percentage scores are shown only in developer/admin views. User-facing UI shows the three-tier indicator only.

---

## Sample Data Strategy

**4 synthetic contracts × 3 versions = 12 documents**, plus 1 scanned PDF:

| Contract | Type | Hierarchy | Versions | Key Changes to Test |
|---|---|---|---|---|
| **Acme-TechCorp SaaS Agreement** | SaaS License | Standalone | v1 → v2 → v3 | SLA 99.9%→99.5% (substantive), "30 days"→"thirty (30) days" (cosmetic 🔧), commission 10%→12%, added data protection clause (novel) |
| **GlobalServ Consulting Agreement** | Professional Services | Standalone | v1 → v2 → v3 | Termination "shall"→"may" (🔧 obligation→permission shift), indemnification broadened, exclusivity added in v2 then **removed in v3** (🔧 reversion test via lineage), section renumbering between v2→v3 (🔧 clause identity test) |
| **MedTech Licensing Agreement** | IP License | Standalone | v1 → v2 → v3 | Royalty rate change, non-compete scope expanded, auto-renewal added without opt-out (risk flag), "Company shall indemnify Partner" → "Partner shall indemnify Company" (🔧 obligation direction swap — tests legal embedding quality) |
| **FinanceCo MSA + SOW** | MSA + SOW | 🔧 Parent-child | MSA v1→v2, SOW v1 | MSA says "per SOW", SOW has actual terms (🔧 cross-document reference test), MSA v2 removes liability cap (unlimited liability risk), MSA amendment overrides payment terms (🔧 precedence test) |

**Ground truth manifest** for each contract includes:
- All expected clause extractions with exact text spans
- All expected changes with categorization
- 🔧 Known cosmetic changes that should NOT be flagged
- 🔧 Cross-references that should be resolved
- All expected risk flags
- All expected lifecycle dates

---

## Verification Plan 🔧

### Positive Tests (Things That Should Work)

| Test | What It Verifies | Success Criteria |
|------|-----------------|------------------|
| Ingestion accuracy | Extracted text matches source | Fuzzy match > 95% against known content |
| Clause extraction recall | All known clauses found | ≥ 90% of ground truth clauses extracted |
| Clause classification accuracy | Correct category assignment | ≥ 85% accuracy against ground truth |
| Comparison change detection | All known changes found | 100% of documented changes detected |
| 🔧 Lineage tracking | Renumbered clauses linked correctly | Section 3.1 in v1 = Section 4.1 in v2 (renumbered) linked to same lineage |
| 🔧 Reversion detection | v3 revert to v1 detected deterministically | Exclusivity clause removal in v3 flagged as reversion, not just deletion |
| Query accuracy | Correct answers with valid citations | 15+ predefined queries return correct answers |
| Risk detection | All planted risks flagged | 100% of intentional risk patterns detected |
| Date extraction | Correct dates and renewal logic | All dates match ground truth, renewal computation correct |

### 🔧 Negative Tests (Things That Should NOT Happen)

| Test | What It Verifies | Success Criteria |
|------|-----------------|------------------|
| **Cosmetic false positives** | "30 days" → "thirty (30) days" not flagged as substantive | Zero false positives on 5+ known cosmetic changes |
| **Hallucination detection** | System doesn't extract clauses that don't exist | Feed a simple 1-page contract → verify no phantom clauses appear |
| **Direction sensitivity** | "A indemnifies B" ≠ "B indemnifies A" | These are flagged as different, not merged/confused |
| **Synonym suppression** | "shall" → "will" not flagged as change | Zero false positives on obligation-equivalent rewording |
| **Obligation shift detection** | "shall" → "may" IS flagged as substantive | 100% detection of obligation→permission shifts |

### 🔧 Boundary & Edge Case Tests

| Test | Input | Expected Behavior |
|------|-------|-------------------|
| Empty PDF | 0-byte or blank PDF | Graceful error: "No extractable content found" |
| Huge contract | 200-page synthetic PDF | Completes within 5 minutes, no memory crash |
| Identical versions | Upload same file as v1 and v2 | "No changes detected" result, not empty/error |
| Corrupted PDF | Truncated file | Graceful error with partial extraction if possible |
| Single-page contract | 1-page NDA | Works correctly, doesn't hallucinate missing sections |
| JSON input | Structured JSON contract | Processes without PDF pipeline, correct clause extraction |

### 🔧 RAG Retrieval Precision Tests

| Query | Expected Source Clause | Test |
|-------|----------------------|------|
| "What is the commission rate?" | Section 3.1 of latest version | Retrieval returns exactly this clause, not an older version |
| "What are the payment terms?" (MSA+SOW) | SOW clause, not MSA "see SOW" reference | 🔧 Reference resolution: MSA → SOW traversal works |
| "What is the commission rate?" (when amendment exists) | Amendment clause, not base MSA clause | 🔧 Precedence: amendment > base agreement |
| "Was the SLA ever below 99%?" | All versions' SLA clauses | Temporal query searches all versions, not just latest |

### Manual Verification

1. **UI Walkthrough**: Navigate all pages, verify dark theme, animations, responsive design
2. **Upload Flow**: Upload PDF → watch pipeline stages → review extracted clauses with confidence badges
3. **Comparison Flow**: Select two versions → verify side-by-side diff → check cosmetic suppression works
4. **Chat Flow**: Ask 5+ queries → verify answers cite correct sources → test precedence scenario
5. **Timeline**: Click through D3 timeline → drill down → verify lineage tracking visualization
6. **Risk Dashboard**: Review flagged risks → verify source text links → check severity is appropriate
7. **🔧 Confidence UI**: Verify low-confidence items are visually distinct and excluded from search

---

## Estimated Effort by Phase

| Phase | Description | Effort | Key Risk |
|---|---|---|---|
| 1 | Scaffolding & Design System | Medium | None — foundation work |
| 2 | Document Ingestion | Large | OCR quality on scanned PDFs |
| 3 | 🔧 Legal Canonicalization | Medium | Synonym coverage completeness |
| 4 | Clause Extraction + 🔧 Source Verification | Large | LLM extraction accuracy, verification false negatives |
| 5 | 🔧 Clause Lineage + Comparison | Large | Alignment accuracy for renumbered clauses |
| 6 | 🔧 Hierarchy-Aware RAG | Large | Precedence rule correctness, reference resolution coverage |
| 7 | Risk Detection | Medium | Rule completeness |
| 8 | Lifecycle Management | Medium | Conditional date logic complexity |
| 9 | Timeline Visualization | Medium | D3 rendering performance with many changes |
| 10 | Security (honest scope) + Dashboard + Polish | Medium | None — defined scope |

Each phase produces a testable increment. Frontend and backend for each feature are built together.
