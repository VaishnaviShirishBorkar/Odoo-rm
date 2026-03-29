import secrets
import string
import base64
import hashlib
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
from jose import jwt, JWTError
from app.config import get_settings

settings = get_settings()
PASSWORD_SCHEME_PREFIX = "bcrypt_sha256"


def _password_bytes(password: str) -> bytes:
    return password.encode("utf-8")


def _prehash_password(password: str) -> bytes:
    digest = hashlib.sha256(_password_bytes(password)).digest()
    return base64.b64encode(digest)


def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(_prehash_password(password), bcrypt.gensalt())
    return f"{PASSWORD_SCHEME_PREFIX}${hashed.decode('utf-8')}"


def verify_password(plain: str, hashed: str) -> bool:
    if hashed.startswith(f"{PASSWORD_SCHEME_PREFIX}$"):
        stored_hash = hashed.split("$", 1)[1].encode("utf-8")
        return bcrypt.checkpw(_prehash_password(plain), stored_hash)

    # Backward compatibility for existing bcrypt hashes already stored.
    return bcrypt.checkpw(_password_bytes(plain), hashed.encode("utf-8"))


def generate_random_password(length: int = 12) -> str:
    chars = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(secrets.choice(chars) for _ in range(length))


def generate_invite_token() -> str:
    return secrets.token_urlsafe(32)


def generate_otp() -> str:
    return str(secrets.randbelow(900000) + 100000)


def hash_otp(otp: str) -> str:
    return hashlib.sha256(otp.encode("utf-8")).hexdigest()


def verify_otp(plain_otp: str, otp_hash: str) -> bool:
    return hash_otp(plain_otp) == otp_hash


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_otp_session_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=5)
    to_encode.update({"exp": expire, "type": "otp_session"})
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        return None
