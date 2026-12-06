import threading

import pandas as pd
from sqlalchemy.orm import Session

from app import models
from member1.analyzer import TicketClassifier

_lock = threading.Lock()
_classifier: TicketClassifier | None = None

REQUIRED_COLUMNS = ["title", "description", "category", "subcategory", "priority", "intent"]


def _build_dataframe(db: Session) -> pd.DataFrame:
    rows = db.query(models.Ticket).all()
    records = [
        {
            "title": row.title,
            "description": row.description,
            "category": row.category,
            "subcategory": row.subcategory,
            "priority": row.priority,
            "intent": row.intent,
        }
        for row in rows
    ]
    return pd.DataFrame(records, columns=REQUIRED_COLUMNS)


def get_classifier(db: Session) -> TicketClassifier:
    global _classifier
    if _classifier is None:
        with _lock:
            if _classifier is None:
                dataframe = _build_dataframe(db)
                if dataframe.empty:
                    raise RuntimeError(
                        "No tickets available to train the classifier."
                    )
                _classifier = TicketClassifier(dataframe=dataframe)
    return _classifier


def reset() -> None:
    global _classifier
    _classifier = None
