from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.schemas import RegisterRequest, LoginRequest
import app.service as service

router = APIRouter(prefix="/auth")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    return service.register_user(db, data.email, data.password)


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    return service.login_user(db, data.email, data.password)