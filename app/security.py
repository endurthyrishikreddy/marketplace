from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import JWTError, jwt
import os

# Use argon2 as primary (better compatibility) with bcrypt as fallback
# Argon2 doesn't have the 72-byte password limit that bcrypt has
PWD_CONTEXT = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")

SECRET_KEY = os.environ.get("MARKETPLACE_SECRET", "dev-secret-key")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def get_password_hash(password: str) -> str:
    # Limit password to a reasonable length for hashing (prevent DoS)
    # Argon2 can handle longer passwords than bcrypt (which has 72-byte limit)
    password = password[:128]
    return PWD_CONTEXT.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Also limit plain password for verification consistency
    plain_password = plain_password[:128]
    return PWD_CONTEXT.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise
