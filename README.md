
# Intelligent IT Ticket Analysis & Resolution Assistant

Hackathon prototype that takes an IT ticket, classifies it, retrieves the most
similar historical tickets with evidence, and recommends a grounded resolution
using Gemini. Analysts can review, accept/reject, export, and track MTTR.

- Backend: FastAPI + SQLAlchemy (SQLite by default, PostgreSQL-ready)
- Retrieval: `sentence-transformers/all-MiniLM-L6-v2` + FAISS cosine index
- Classification: TF-IDF + logistic regression (from `member1/`)
- Recommendation: Gemini (`google-genai`) grounded on retrieved resolved tickets,
  with a deterministic nearest-resolution fallback
- Frontend: React 18 + Vite + TypeScript + Tailwind + React Query + Recharts

## Feature coverage

| Ref | Feature | Where |
|---|---|---|
| FR-01 | Classify category, subcategory, priority, intent | `backend/app/services/classifier.py` |
| FR-02 | Similar-ticket retrieval with evidence + reasons | `backend/app/services/retrieval.py` |
| FR-03 | AI resolution recommendation | `backend/app/services/recommendation.py` |
| FR-04 | Grounded recommendation with citations/evidence | `ai_engine/prompts.py`, recommendation service |
| FR-05 | Low-confidence detection + escalation | `backend/app/services/analysis.py`, thresholds in `config.py` |
| FR-06 | Analyst dashboard + ticket queue + detail view | `frontend/src/pages/*` |
| FR-07 | Accept / reject feedback persisted + audited | `POST /api/analyses/{id}/feedback` |
| FR-08 | Export analysis (JSON / CSV) | `GET /api/analyses/{id}/export?format=csv` |
| FR-09 | MTTR + summary analytics | `backend/app/services/mttr.py`, `GET /api/metrics/*` |

## Repository layout

```
ai_engine/              Reusable Gemini client, prompts, models, pipeline
member1/                Ticket classification (TF-IDF + LogisticRegression)
backend/
  app/
    main.py             FastAPI app, lifespan warmup, CORS
    config.py           Env-driven settings (paths, thresholds, DB, auth)
    database.py         Engine/session/init_db
    models.py           User, Ticket, Analysis, Feedback, AuditLog, Knowledge
    schemas.py          Pydantic request/response models
    security.py         Password hashing + JWT
    deps.py             Auth dependency
    seed.py             10 synthetic tickets + analyst + knowledge articles
    routers/            auth, tickets, analyses, metrics, index, health, audit
    services/           classifier, retrieval, recommendation, mttr, runtime, analysis
  data/                 SQLite DB + FAISS index (git-ignored artifacts)
  scripts/
    generate_reports.py Regenerates docs/EVALUATION.md and docs/EXAMPLES.md
  tests/                pytest suite (API, security, services)
frontend/
  src/
    api/                axios client + shared TypeScript types
    auth/               JWT auth context
    components/         Layout, badges, confidence bars, evidence, feedback
    pages/              Login, Dashboard, Analyze, Tickets, TicketDetail
docs/
  ARCHITECTURE.md       Components, data model, request flow, trade-offs
  EVALUATION.md         Methodology + measured results + limitations
  EXAMPLES.md           Four worked examples with evidence and recommendations
```

## Quick start (Windows PowerShell)

Prerequisites: Python 3.12+ (tested on 3.14), Node 20+.

```powershell
# 1. Environment
Copy-Item .env.example .env        # then set GEMINI_API_KEY in .env
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m pip install -r backend\requirements.txt

# 2. Backend (creates and seeds the SQLite DB on first start)
Set-Location backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload
# API docs: http://localhost:8000/docs

# 3. Frontend (new terminal)
Set-Location frontend
npm install
npm run dev
# UI: http://localhost:5173 (proxies /api to localhost:8000)
```

Login with the seeded analyst: `analyst` / `analyst123`.

On first start the backend seeds 10 synthetic tickets (T001–T010), builds the
FAISS index, and trains the classifier. Without `GEMINI_API_KEY` the app still
works and uses the fallback resolution with `answer_source = "fallback"`.

## Configuration

All settings are environment variables loaded from `.env` (see `.env.example`):

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | — | Enables LLM recommendations |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Working model for this project |
| `GEMINI_TIMEOUT_MS` / `GEMINI_MAX_RETRIES` | `30000` / `2` | LLM resilience |
| `DATABASE_URL` | SQLite `backend/data/app.db` | Swap to `postgresql+psycopg://...` |
| `JWT_SECRET` | dev-only default | Must be >= 32 bytes (PyJWT HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `720` | Token lifetime |
| `SEED_ANALYST_USERNAME/PASSWORD` | `analyst` / `analyst123` | Seeded login |
| `LOW_SIMILARITY_THRESHOLD` | `35` | Top similarity below this flags low confidence |
| `LOW_ANSWER_CONFIDENCE` | `60` | Recommendation confidence below this flags low confidence |
| `LOW_CLASSIFICATION_CONFIDENCE` | `30` | Classification confidence below this flags low confidence (tuned for the small synthetic set) |
| `TOP_K_SIMILAR` | `3` | Evidence tickets returned |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Allowed frontend origins |

## API overview

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/login` | — | Get JWT |
| GET | `/api/auth/me` | yes | Current user |
| POST | `/api/tickets/analyze` | yes | Create + analyze a ticket |
| POST | `/api/tickets/{id}/analyze` | yes | Re-analyze an existing ticket |
| GET | `/api/tickets` | — | Filter (`q`, `category`, `priority`, `status`, dates) + paging |
| GET | `/api/tickets/filters` | — | Distinct filter values |
| GET | `/api/tickets/{id}` | — | Ticket + analyses + feedback |
| PATCH | `/api/tickets/{id}/status` | yes | Update status (sets/reset `resolved_at`) |
| GET | `/api/analyses/{id}` | — | Analysis detail |
| POST | `/api/analyses/{id}/feedback` | yes | Accept/reject with comment |
| GET | `/api/analyses/{id}/export?format=json\|csv` | — | Export |
| GET | `/api/metrics/mttr` | — | MTTR vs baseline, per category |
| GET | `/api/metrics/summary` | — | Volumes, rates, confidence, latency |
| POST | `/api/index/rebuild` | yes | Rebuild FAISS from DB |
| GET | `/api/index/status` | — | Index readiness/vector count |
| GET | `/api/health` | — | DB, seed count, FAISS, LLM status |
| GET | `/api/audit` , `/api/audit/{ticket_id}` | — | Audit trail |

## Tests and verification

```powershell
# Root AI-engine/classifier suite (unittest)
.\venv\Scripts\python.exe -m unittest discover -s tests -t .

# Backend suite (uses a temp SQLite DB and disables the LLM)
Set-Location backend
..\venv\Scripts\python.exe -m pytest -q

# Frontend type-check + production build
Set-Location ..\frontend
npm run build
```

Current status: 27 root tests, 27 backend tests, frontend `tsc` + `vite build`
all pass. A live smoke test verified login → analyze (Gemini) → MTTR → Vite
proxy.

## Evaluation and examples

```powershell
.\venv\Scripts\python.exe backend\scripts\generate_reports.py
```

This uses a throw-away database and writes:

- `docs/EVALUATION.md` — leave-one-out classification accuracy, Hit@3 duplicate
  retrieval, MTTR vs baseline, observed errors, limitations.
- `docs/EXAMPLES.md` — four worked examples (VPN, Outlook, printer, ambiguous)
  with classification, ranked evidence, and recommendations.

Highlights: duplicate Hit@3 = 83.33%; MTTR improvement = 28.19% vs synthetic
baseline. Classification is a baseline on 10 synthetic tickets and is expected
to improve with real data.

## Reset demo data

```powershell
Remove-Item backend\data\app.db, backend\data\faiss.index, backend\data\faiss_ids.json -ErrorAction SilentlyContinue
```

The next backend start reseeds deterministically.

## Design decisions

- **SQLite now, PostgreSQL later.** `DATABASE_URL` is the only change; models use
  portable types and naive-UTC timestamps.
- **Hybrid AI.** Local classification and retrieval keep latency/cost low and
  give deterministic evidence; Gemini only writes the final recommendation
  grounded on that evidence.
- **Fallback first.** Missing key, LLM errors, or low confidence produce a
  transparent fallback (nearest resolution) and an explicit escalation flag
  instead of a silent failure.
- **Evidence is first-class.** Each similar ticket carries similarity, matched
  fields, excerpt, resolution, and a human-readable reason, surfaced in the UI
  and exports.
- **Auditability.** Analyses, status changes, and feedback are logged.

## Limitations / next steps

- Synthetic 10-ticket dataset; retrain/re-evaluate on real tickets.
- Classification baseline is weak on sparse subcategories (see evaluation).
- Retrieval is an in-process FAISS `IndexFlatIP`; move to persisted/sharded ANN
  and role-scoped access for production.
- No PII redaction; auth is single-role JWT without refresh/rotation.
- LLM narrative text is non-deterministic; structured fields are validated.
#   H C L _ A I _ T i c k e t _ c l a s s i f i c a t i o n 
 
 
=======
# AI_TICKET_CLASSIFICATION
>>>>>>> 2e4dd2cb4bc04dbdc8671c81a1e4cf5756e508d5
=======
# AI_TICKET_CLASSIFICATION
>>>>>>> origin/main
