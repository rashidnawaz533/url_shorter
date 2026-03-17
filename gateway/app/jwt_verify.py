from typing import Optional
from jose import jwt, JWTError, ExpiredSignatureError
from fastapi import HTTPException, status

PUBLIC_KEY = open("keys/public_key.pem").read()

ISSUER = "https://auth.myapp.com"
ALGORITHM = "RS256"


def verify_jwt(token: str, service_name: str, required_role: Optional[str] = None):
    """
    Verify a JWT token for multi-service gateway access.
    """

    try:
        payload = jwt.decode(
            token,
            PUBLIC_KEY,
            algorithms=[ALGORITHM],
            issuer=ISSUER,
            options={
                "verify_aud": False
            }
        )

        # -------------------------
        # Audience Validation
        # -------------------------
        aud = payload.get("aud")

        if isinstance(aud, str):
            aud = [aud]

        if not aud or service_name not in aud:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Token not valid for service '{service_name}'"
            )

        # -------------------------
        # Role Validation
        # -------------------------
        if required_role:
            role = payload.get("role")

            if role != required_role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Forbidden: insufficient role"
                )

        return payload

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )