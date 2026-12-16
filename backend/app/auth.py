"""Register and log in with email and password (the user, 17 Dec 2026: "registration should happen with email and
password (for now), passwords must be hashed and saved to db").

    POST /auth/register  {"email", "password"}  -> 201 {"id", "email", "created"}
    POST /auth/login     {"email", "password"}  -> {"access_token", "token_type": "bearer", "expires_in"}
    GET  /auth/me        header "Authorization: Bearer <token>"  -> {"id", "email", "created", "last_login"}

Passwords are hashed with Argon2 (pwdlib); only the hash is stored. Login gives a signed token (JWT, HS256) that
expires after TOKEN_HOURS; its key is BACKEND_SECRET_KEY from backend/.env (never in git).
"""
from datetime import datetime, timedelta, timezone
import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field

load_dotenv()

TOKEN_HOURS = 24
ALGORITHM = "HS256"
MIN_PASSWORD = 8
hasher = PasswordHash.recommended()  # Argon2id
# Checked when an email is unknown, so a wrong email takes as long as a wrong password
_DUMMY_HASH = hasher.hash("no such user: compare against something")

router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


def secret():
    key = os.environ.get("BACKEND_SECRET_KEY")
    if not key or len(key) < 32:
        raise RuntimeError("Set BACKEND_SECRET_KEY (32+ random characters) in backend/.env")
    return key


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=MIN_PASSWORD, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


def public(user):
    return {k: user.get(k) for k in ("id", "email", "created", "last_login")}


def make_token(user_id):
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "iat": now, "exp": now + timedelta(hours=TOKEN_HOURS)}, secret(),
                      algorithm=ALGORITHM)


def _store():
    from app import main  # the one store the app uses (tests swap it)
    return main.store


def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    """The logged-in user from the request's bearer token; 401 otherwise."""
    if not creds:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Log in first.", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(creds.credentials, secret(), algorithms=[ALGORITHM])
        user = _store().user(int(claims["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if not user:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Your session is not valid or has expired: log in again.",
                            headers={"WWW-Authenticate": "Bearer"})
    return user


@router.post("/register", status_code=201)
def register(body: Credentials):
    user = _store().add_user(body.email.lower(), hasher.hash(body.password))
    if not user:
        raise HTTPException(status.HTTP_409_CONFLICT, "This email is already registered.")
    return public(user)


@router.post("/login")
def login(body: LoginIn):
    user = _store().user_by_email(body.email.lower())
    ok = hasher.verify(body.password, user["password_hash"] if user else _DUMMY_HASH)
    if not (user and ok):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password.")
    _store().logged_in(user["id"])
    return {"access_token": make_token(user["id"]), "token_type": "bearer", "expires_in": TOKEN_HOURS * 3600}


@router.get("/me")
def me(user=Depends(current_user)):
    return public(user)
