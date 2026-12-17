from typing import Generic, TypeVar, Type
from sqlmodel import Session, select


T = TypeVar("T")


class BaseRepository(Generic[T]):

    def __init__(self, session: Session, model: Type[T]):
        self.session = session
        self.model = model


    def get_by_id(self, id: int) -> T | None:
        return self.session.get(self.model, id)

    def get_all(self, skip: int = 0, limit: int = 20) -> list[T]:
        statament = select(self.model).offset(skip).limit(limit)
        return list(self.session.exec(statament).all())

    def add(self, entity: T) -> T:
        self.session.add(entity)
        self.session.flush()  # Envía a la BD para obtener ID sin hacer commit aún
        self.session.refresh(entity)
        return entity

    def delete(self, entity: T) -> None:
        self.session.delete(entity)
        self.session.flush()