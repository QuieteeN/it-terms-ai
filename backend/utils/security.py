"""Password hashing and signed JWTs; secret never logged."""
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from backend.core.config import get_settings

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def hash_password(password: str) -> str:
    if len(password) < 8 or len(password.encode('utf-8')) > 72:
        raise ValueError('Password must be 8+ characters and at most 72 bytes')
    return pwd_context.hash(password)

def verify_password(plain: str, password_hash: str) -> bool:
    return pwd_context.verify(plain, password_hash)

def create_access_token(user_id: int) -> str:
    settings = get_settings()
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRATION_MINUTES)
    return jwt.encode({'sub':str(user_id),'exp':expires}, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> int:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        value = payload.get('sub')
        if not value or not str(value).isdigit():
            raise ValueError('Missing subject')
        return int(value)
    except (JWTError, ValueError) as exc:
        raise ValueError('Invalid or expired token') from exc
