# Architecture

## System context

```
                    ┌──────────────────────────────┐
                    │   React + Vite (port 5173)   │
                    │  Login · Dashboard · Queue   │
                    │  Analyze · Ticket detail     │
                    └──────────────┬───────────────┘
                                   │  /api (axios, JWT)
                    ┌──────────────▼───────────────┐
                    │       FastAPI (8000)         │
                    │  routers → services → ORM    │
                    └───┬──────────┬──────────┬────┘
                        │          │          │
             ┌──────────▼──┐  ┌────▼─────┐  ┌─▼──────────────┐
             │  SQLAlchemy │  │  FAISS   │  │  Gemini API    │
             │ SQLite/PG   │  │  index   │  │ google-genai   │
             └─────────────┘  └──────────┘  └────────────────┘
                        │          │
             ┌──────────▼──────────▼──────────┐
             │ sentence-transformers embedder  │
             │ all-MiniLM-L6-v2                │
             └─────────────────────────────────┘
```

## Backend layering

- **Routers** (`app/routers/*`) validate requests, enforce auth, and shape
  responses. No business logic beyond orchestration.
- **Services** (`app/services/*`) hold classification, retrieval,
  recommendation, MTTR, runtime caches, and analysis orchestration.
- **Models/schemas** separate persistence (`models.py`) from API contracts
  (`schemas.py`).
- **Reusable AI layer** (`ai_engine/`) owns the Gemini client, prompts, and
  Pydantic outputs; the backend does not call the SDK directly for generation.
- **Classifier layer** (`member1/analyzer.py`) is reused unchanged via the
  dataframe constructor, keeping the hackathon components independent.

## Analysis request flow

`POST /api/tickets/analyze` with a JWT:

1. `tickets.py` creates a `Ticket` (`status=new`, `category/subcategory/intent=Unknown`) and flushes to get an id.
2. `run_analysis` builds query text from title, description, symptoms, service, and category.
3. `classifier.get_classifier(db)` returns a cached `TicketClassifier` trained on all tickets; it predicts category, subcategory, priority, intent, and confidence. Unknown ticket fields are filled from the prediction.
4. `retriever.search(text, top_k, exclude_id)` embeds the query, normalizes it, and queries the cached FAISS `IndexFlatIP` (inner product = cosine on normalized vectors). Each hit is enriched into an evidence object: ticket id/external id, title, excerpt, description, symptoms, resolution, category, affected_service, similarity %, matched fields, and a reason.
5. `recommendation.recommend` keeps only evidence that has a resolution, remaps `ticket_id` to the human-friendly external id for grounding, and either:
   - calls Gemini through `generate_answer_from_tickets(query, context_items)` (structured answer, referenced ticket ids, confidence, escalation), or
   - uses the deterministic fallback: cite the top resolved ticket's resolution.
6. Confidence rules: `low_similarity = top_similarity < 35`, `low_answer = confidence < 60`, `low_classification = classification_confidence < 30`; escalation is forced when similarity is low, no evidence exists, or the model asks for it.
7. The `Analysis` row and an `AuditLog` event are persisted; `ticket.recommendation_at` is set once. The API returns the ticket and analysis.

LLM failures are caught: the response falls back with `answer_source="fallback"` instead of failing the request.

## Data model

All ids are UUID strings; timestamps are naive UTC for SQLite/PostgreSQL parity.

| Table | Key columns |
|---|---|
| `users` | id, username (unique), password_hash, salt, role, created_at |
| `tickets` | id, external_id (unique, nullable), title, description, symptoms, resolution, category, subcategory, priority, intent, application, affected_service, environment, assignment_group, status, reporter, is_synthetic, created_at, updated_at, recommendation_at, resolved_at, baseline_minutes |
| `analyses` | id, ticket_id, classification (JSON), similar_tickets (JSON), recommendation, recommendation_confidence, classification_confidence, needs_escalation, low_confidence, answer_source, model_name, latency_ms, reviewer_decision, created_at |
| `feedback` | id, analysis_id, decision, comment, reviewer, created_at |
| `audit_log` | id, ticket_id, analysis_id, event_type, actor, payload (JSON), created_at |
| `knowledge` | id, title, content, category, affected_service, created_at |

`Analysis.classification` stores the full classification output; `similar_tickets`
stores the evidence list, so the UI and exports are reproducible without
re-running retrieval.

## Index and model lifecycle

- `runtime._retriever` is a process-wide singleton built from all tickets at
  startup (or first use) and saved to `backend/data/faiss.index` +
  `faiss_ids.json`.
- `classifier._classifier` is a singleton trained on all tickets at first use.
- `POST /api/index/rebuild` rebuilds the FAISS index and resets the classifier,
  which is the intended step after bulk imports or resolving new tickets.
- Newly analyzed tickets are **not** added to the live index until rebuild; this
  keeps analysis latency predictable and avoids self-matches.

## Frontend

- `AuthContext` stores the JWT (localStorage), attaches it via an axios
  interceptor, and routes unauthenticated users to `/login`.
- `api/client.ts` wraps the backend; `api/types.ts` mirrors the response schemas.
- Pages: `Dashboard` (summary + MTTR charts), `Analyze` (form → classification,
  evidence, recommendation, feedback), `Tickets` (search/filter/paging),
  `TicketDetail` (history, evidence, status change, export).
- Components isolate badges, confidence bars, classification grid, evidence
  cards, recommendation panel, and feedback buttons.
- Vite dev server proxies `/api` to `http://localhost:8000`, so the frontend
  never needs CORS in development.

## Security and audit

- Passwords are salted and hashed with the project's `security.hash_password`
  (PBKDF2-SHA256). JWT is HS256 with a >= 32-byte secret and configurable
  expiry; `get_current_user` is the single auth dependency.
- Write endpoints (analyze, status, feedback, rebuild) require a token; read
  endpoints are open for demo simplicity.
- Every analysis, status change, and feedback submission writes an `audit_log`
  row with actor and payload. Analyses are exportable as JSON or CSV.
- Secrets come from `.env`; `.env.example` contains only placeholders.

## Trade-offs and extensibility

- **SQLite → PostgreSQL:** change `DATABASE_URL`; models avoid dialect-specific
  types. The optional `psycopg[binary]` driver is already in requirements.
- **Retrieval scale:** `IndexFlatIP` is exact and simple for 10–10k tickets;
  swap in `IndexIVFFlat`/HNSW and persist embeddings for larger corpora.
- **Classification quality:** the TF-IDF + logistic-regression baseline is
  intentionally lightweight and reuses `member1/`; replace or fine-tune with
  more labeled data while keeping the same `classify(text)` contract.
- **LLM cost/latency:** Gemini is only called when resolved evidence exists;
  otherwise the fallback answers immediately. Timeout and retries are
  configurable.
- **Single-role auth:** sufficient for the demo; add roles/refresh tokens and
  per-tenant scoping for production.
