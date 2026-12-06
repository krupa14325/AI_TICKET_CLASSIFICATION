import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_DATA_PATH = Path(
    os.getenv("TICKETS_DATA_PATH", PROJECT_ROOT / "Data" / "tickets.csv")
)

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

TOP_K_SIMILAR = int(os.getenv("TOP_K_SIMILAR", "3"))

LLM_TIMEOUT_MS = int(os.getenv("GEMINI_TIMEOUT_MS", "30000"))
LLM_MAX_RETRIES = int(os.getenv("GEMINI_MAX_RETRIES", "2"))
