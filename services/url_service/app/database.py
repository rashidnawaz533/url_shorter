from sqlmodel import SQLModel, create_engine, Session
import os

DATABASE_URL = "postgresql://admin:admin@postgres:5432/auth_db"

engine = create_engine(DATABASE_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session


def create_db():
    SQLModel.metadata.create_all(engine)