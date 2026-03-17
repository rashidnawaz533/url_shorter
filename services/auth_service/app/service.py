from sqlalchemy.orm import Session
from app.models import User
from app.security import verify_password, hash_password
from app.jwt_handler import create_access_token, create_refresh_token
from fastapi import HTTPException


def register_user(db: Session, email: str, password: str):

    user = User(
        email=email,
        password=hash_password(password)
    )

    db.add(user)
    db.commit()

    return {"message": "registered"}


def login_user(db: Session, email: str, password: str):

    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(401, "Invalid credentials")

    if not verify_password(password, user.password):
        raise HTTPException(401, "Invalid credentials")

    aud = ["auth_service", "user_service","url_service","analytics_service"]
    access_token = create_access_token(user_id=str(user.id), role=str(user.role), aud=aud)
    refresh_token = create_refresh_token(user_id=str(user.id))
    return {"access_token": access_token, "refresh_token": refresh_token,"user": {"id": str(user.id), "role": user.role}}