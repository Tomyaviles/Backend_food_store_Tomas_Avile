from abc import ABC
from sqlmodel import Session
from app.db.database import session_factory





class UnitOfWork(ABC):

    def __init__(self) -> None:
        self.session: Session | None = None


    def __enter__(self):
        self.session = session_factory()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.session is None:
            return
        try:
            if exc_type is not None:
                self.session.rollback()
            else: 
                self.session.commit()
        finally:
            self.session.close()

            