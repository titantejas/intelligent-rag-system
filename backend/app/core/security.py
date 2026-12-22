import os
import secrets
import sys
import jwt

from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from pwdlib import PasswordHash

from app.core.paths import DATA_DIR


# Load the development environment only outside the frozen application.
if not getattr(sys, "frozen", False):
    BACKEND_DIR = Path(__file__).resolve().parents[2]
    load_dotenv(BACKEND_DIR / ".env")


def get_jwt_secret() -> str:
    configured_secret = os.getenv("JWT_SECRET_KEY", "")

    if configured_secret:
        if len(configured_secret) < 32:
            raise RuntimeError(
                "JWT_SECRET_KEY must contain at least 32 characters."
            )
        return configured_secret

    secret_file = DATA_DIR / ".jwt_secret"

    if secret_file.exists():
        secret = secret_file.read_text(encoding="utf-8").strip()
    else:
        secret = secrets.token_urlsafe(48)

        # Exclusive creation prevents overwriting an existing secret.
        try:
            with secret_file.open("x", encoding="utf-8") as file:
                file.write(secret)
        except FileExistsError:
            secret = secret_file.read_text(
                encoding="utf-8"
            ).strip()

    if len(secret) < 32:
        raise RuntimeError("Stored JWT secret is invalid.")

    return secret


JWT_SECRET_KEY = get_jwt_secret()
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return password_hash.verify(plain_password, hashed_password)
    except Exception:
        return False


def create_access_token(
    user_id: int,
    role: str,
) -> tuple[str, str, datetime]:

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token_id = str(uuid4())

    payload = {
        "sub": str(user_id),
        "role": role,
        "jti": token_id,
        "iat": now,
        "exp": expires_at,
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    return token, token_id, expires_at
