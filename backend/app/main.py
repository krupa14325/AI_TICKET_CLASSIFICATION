from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import SessionLocal, init_db
from app.routers import analyses, audit, auth, health, index, metrics, tickets
from app.seed import seed_database
from app.services import runtime
from app.services.classifier import get_classifier


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with SessionLocal() as db:
        result = seed_database(db)
        print(f"Seed result: {result}")
        try:
            runtime.get_retriever(db)
            get_classifier(db)
            print("Classifier and FAISS index ready.")
        except Exception as exc:  # pragma: no cover - warmup best effort
            print(f"Warmup warning: {exc}")
    yield


app = FastAPI(
    title="Intelligent IT Ticket Analysis & Resolution Assistant",
    description=(
        "Classifies tickets, retrieves similar historical cases with FAISS, "
        "and recommends evidence-backed resolutions using Gemini."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router_module in (
    auth,
    tickets,
    analyses,
    metrics,
    index,
    health,
    audit,
):
    app.include_router(router_module.router)


@app.get("/")
def root() -> dict:
    return {
        "service": "IT Ticket Analysis & Resolution Assistant",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }
