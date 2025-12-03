from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    clear_refresh_cookie,
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_token,
    set_refresh_cookie,
    verify_password,
)
from app.dependencies.auth import require_active_user
from app.models.database import get_db
from app.models.models import RefreshToken, User

router = APIRouter()


class UserRead(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_active: bool

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    expires_in: int
    user: UserRead


class RegisterSchema(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class LoginSchema(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


def _normalise_email(email: str) -> str:
    return email.strip().lower()


def _is_password_strong(password: str) -> bool:
    has_upper = any(ch.isupper() for ch in password)
    has_lower = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_symbol = any(not ch.isalnum() for ch in password)
    return has_upper and has_lower and has_digit and has_symbol


def _issue_tokens(response: Response, user: User, db: Session, request: Request) -> AuthResponse:
    access_token = create_access_token(user.id)
    expires_in = settings.access_token_expire_minutes * 60

    refresh_token_raw = generate_refresh_token()
    refresh_expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)

    refresh_token = RefreshToken(
        token_hash=hash_token(refresh_token_raw),
        user_id=user.id,
        user_agent=request.headers.get('user-agent'),
        ip_address=request.client.host if request.client else None,
        expires_at=refresh_expires_at,
    )
    db.add(refresh_token)
    db.commit()

    set_refresh_cookie(response, refresh_token_raw, refresh_expires_at)
    return AuthResponse(access_token=access_token, expires_in=expires_in, user=user)


@router.post('/register', response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: RegisterSchema, response: Response, request: Request, db: Session = Depends(get_db)):
    email = _normalise_email(payload.email)

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='E-mail já cadastrado')

    if not _is_password_strong(payload.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Senha deve conter letras maiúsculas, minúsculas, números e caracteres especiais.',
        )

    user = User(
        name=payload.name.strip(),
        email=email,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return _issue_tokens(response, user, db, request)


@router.post('/login', response_model=AuthResponse)
def login_user(payload: LoginSchema, response: Response, request: Request, db: Session = Depends(get_db)):
    email = _normalise_email(payload.email)
    user = db.query(User).filter(User.email == email).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Credenciais inválidas')

    user.last_login_at = datetime.utcnow()
    db.commit()

    return _issue_tokens(response, user, db, request)


@router.post('/refresh', response_model=AuthResponse)
def refresh_access_token(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_token = request.cookies.get(settings.refresh_cookie_name)
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token de atualização ausente')

    token_hash = hash_token(raw_token)
    db_token = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()

    if db_token is None or db_token.revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token inválido')

    if db_token.expires_at < datetime.utcnow():
        db_token.revoked = True
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token expirado')

    user = db.query(User).filter(User.id == db_token.user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Usuário não encontrado')

    db_token.revoked = True

    new_refresh_raw = generate_refresh_token()
    refresh_expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)

    new_refresh = RefreshToken(
        token_hash=hash_token(new_refresh_raw),
        user_id=user.id,
        user_agent=request.headers.get('user-agent'),
        ip_address=request.client.host if request.client else None,
        expires_at=refresh_expires_at,
    )
    db.add(new_refresh)
    db_token.replaced_by_token = new_refresh.token_hash
    db.commit()

    set_refresh_cookie(response, new_refresh_raw, refresh_expires_at)

    access_token = create_access_token(user.id)
    expires_in = settings.access_token_expire_minutes * 60

    return AuthResponse(access_token=access_token, expires_in=expires_in, user=user)


@router.post('/logout', status_code=status.HTTP_204_NO_CONTENT)
def logout_user(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_token = request.cookies.get(settings.refresh_cookie_name)
    if raw_token:
        token_hash = hash_token(raw_token)
        db_token = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
        if db_token:
            db_token.revoked = True
            db.commit()
    clear_refresh_cookie(response)


@router.get('/me', response_model=UserRead)
def read_current_user(current_user: User = Depends(require_active_user)):
    return current_user
