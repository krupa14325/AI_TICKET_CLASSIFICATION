import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "backend" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _resolve(path_value: str | None, default: Path) -> Path:
    path = Path(path_value) if path_value else default
    if not path.is_absolute():
        path = (PROJECT_ROOT / path).resolve()
    return path


class Settings:
    project_root: Path = PROJECT_ROOT
    data_dir: Path = DATA_DIR

    database_url: str = os.getenv("DATABASE_URL") or (
        f"sqlite:///{(DATA_DIR / 'app.db').as_posix()}"
    )

    jwt_secret: str = os.getenv(
        "JWT_SECRET",
        "dev-only-secret-key-change-me-0123456789abcdef",
    )
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "720")
    )

    seed_analyst_username: str = os.getenv("SEED_ANALYST_USERNAME", "analyst")
    seed_analyst_password: str = os.getenv("SEED_ANALYST_PASSWORD", "analyst123")

    low_similarity_threshold: float = float(
        os.getenv("LOW_SIMILARITY_THRESHOLD", "35")
    )
    low_answer_confidence: float = float(
        os.getenv("LOW_ANSWER_CONFIDENCE", "60")
    )
    low_classification_confidence: float = float(
        os.getenv("LOW_CLASSIFICATION_CONFIDENCE", "30")
    )

    top_k_similar: int = int(os.getenv("TOP_K_SIMILAR", "3"))
    embedding_model_name: str = os.getenv(
        "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    faiss_index_path: Path = _resolve(
        os.getenv("FAISS_INDEX_PATH"), DATA_DIR / "faiss.index"
    )
    faiss_ids_path: Path = _resolve(
        os.getenv("FAISS_IDS_PATH"), DATA_DIR / "faiss_ids.json"
    )

    cors_origins: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ]


settings = Settings()
