from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from backend.api.deps import get_current_user
from backend.db.models import User
from backend.db.session import get_db
from backend.utils.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix='/auth', tags=['auth'])

class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post('/register', status_code=201)
async def register(data: Credentials, db: AsyncSession = Depends(get_db)):
    if await db.scalar(select(User.id).where(User.email == data.email.lower())):
        raise HTTPException(status_code=409, detail='Email already registered')
    user = User(email=data.email.lower(), password_hash=hash_password(data.password), role='viewer')
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail='Email already registered') from None
    await db.refresh(user)
    return {'id': user.id, 'email':user.email, 'role':user.role}

@router.post('/login')
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    if not user.is_active:
        raise HTTPException(status_code=403, detail='Inactive account')
    return {'access_token': create_access_token(user.id), 'token_type':'bearer'}

@router.get('/me')
async def me(user: User = Depends(get_current_user)):
    return {'id':user.id, 'email':user.email, 'role':user.role, 'is_active':user.is_active}
