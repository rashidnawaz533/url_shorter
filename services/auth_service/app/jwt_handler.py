from datetime import datetime, timedelta
from jose import jwt

PRIVATE_KEY = open("keys/private_key.pem").read()
ISSUER = "https://auth.myapp.com"

ACCESS_EXPIRE_MINUTES = 15
REFRESH_EXPIRE_DAYS = 7

def create_access_token(user_id: str, role: str, aud: list):
    payload = {
        "sub": user_id,
        "role": role,
        "iss": ISSUER,
        "aud": aud,
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_EXPIRE_MINUTES),
        "type": "access"
    }
    return jwt.encode(payload, PRIVATE_KEY, algorithm="RS256")


def create_refresh_token(user_id: str):
    payload = {
        "sub": user_id,
        "iss": ISSUER,
        "aud": ["auth-service"],  # Only auth service can accept refresh
        "exp": datetime.utcnow() + timedelta(days=REFRESH_EXPIRE_DAYS),
        "type": "refresh"
    }
    return jwt.encode(payload, PRIVATE_KEY, algorithm="RS256")