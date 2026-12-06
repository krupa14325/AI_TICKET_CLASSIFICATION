import threading

from sqlalchemy.orm import Session

from app import models
from app.services import classifier as classifier_service
from app.services import retrieval
from app.services.retrieval import TicketRetriever

_lock = threading.Lock()
_retriever: TicketRetriever | None = None


def get_retriever(db: Session) -> TicketRetriever:
    global _retriever
    if _retriever is None:
        with _lock:
            if _retriever is None:
                tickets = db.query(models.Ticket).all()
                _retriever = retrieval.build_retriever(tickets)
    return _retriever


def rebuild(db: Session) -> TicketRetriever:
    global _retriever
    tickets = db.query(models.Ticket).all()
    _retriever = retrieval.build_retriever(tickets)
    classifier_service.reset()
    return _retriever


def is_ready() -> bool:
    return _retriever is not None
