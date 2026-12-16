"""Register and log in with email and password (the user, 17 Dec 2026: "registration should happen with email and
password (for now), passwords must be hashed and saved to db").

    POST /auth/register  {"email", "password"}  -> 201 {"id", "email", "created"}
    POST /auth/login     {"email", "password"}  -> {"access_token", "token_type": "bearer", "expires_in"}
    Limits: 5 wrong passwords per email or 20 per address in 15 min, 2 registrations per address an hour -> 429
    GET  /auth/me        header "Authorization: Bearer <token>"  -> {"id", "email", "created", "last_login"}

Passwords are hashed with Argon2 (pwdlib); only the hash is stored. Login gives a signed token (JWT, HS256) that
expires after TOKEN_HOURS; its key is BACKEND_SECRET_KEY from backend/.env (never in git).
"""
from datetime import datetime, timedelta, timezone
import os

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Request, status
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

# Brute-force limits (the user, 17 Dec 2026: "please add brute force protection on login and register"), counted in the
# database (auth_attempts), so they hold across restarts. Past one the answer is 429 with Retry-After, the password is
# not even checked. The same answer for every email, registered or not, so the limits tell nothing about accounts.
LOGIN_FAILS_PER_EMAIL = 5      # wrong passwords for one email ...
LOGIN_FAILS_PER_IP = 20        # ... or from one address (many emails tried) ...
LOGIN_WINDOW_MIN = 15          # ... within this many minutes
REGISTERS_PER_IP = 2           # registrations from one address (the user, 17 Dec 2026: "2 registrations per hour") ...
REGISTER_WINDOW_MIN = 60       # ... within this many minutes
# Behind the HTTPS proxy (later) every request comes from the proxy: set TRUST_PROXY=1 so the visitor's address is
# read from X-Forwarded-For. Without the proxy it must stay off: anyone could send that header.
TRUST_PROXY = os.environ.get("TRUST_PROXY") == "1"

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


def client_ip(request):
    if TRUST_PROXY and request.headers.get("x-forwarded-for"):
        return request.headers["x-forwarded-for"].split(",")[0].strip()
    return request.client.host if request.client else None


def _wait(n, oldest, limit, window_min, message):
    """429 when n attempts reached the limit: Retry-After is when the oldest of them leaves the window."""
    if n < limit:
        return
    from app.store import now
    seconds = max(int((oldest + timedelta(minutes=window_min) - now()).total_seconds()), 1)
    minutes = -(-seconds // 60)
    raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, f"{message} Try again in {minutes} minute"
                        f"{'s' if minutes != 1 else ''}.", headers={"Retry-After": str(seconds)})


@router.post("/register", status_code=201)
def register(body: Credentials, request: Request):
    ip = client_ip(request)
    _wait(*_store().attempts("register", REGISTER_WINDOW_MIN, ip=ip), REGISTERS_PER_IP, REGISTER_WINDOW_MIN,
          "Too many registrations from your connection.")
    _store().add_attempt("register", body.email.lower(), ip)
    user = _store().add_user(body.email.lower(), hasher.hash(body.password))
    if not user:
        raise HTTPException(status.HTTP_409_CONFLICT, "This email is already registered.")
    return public(user)


@router.post("/login")
def login(body: LoginIn, request: Request):
    email, ip = body.email.lower(), client_ip(request)
    _wait(*_store().attempts("login_failed", LOGIN_WINDOW_MIN, email=email), LOGIN_FAILS_PER_EMAIL, LOGIN_WINDOW_MIN,
          "Too many wrong passwords for this email.")
    _wait(*_store().attempts("login_failed", LOGIN_WINDOW_MIN, ip=ip), LOGIN_FAILS_PER_IP, LOGIN_WINDOW_MIN,
          "Too many wrong passwords from your connection.")
    user = _store().user_by_email(email)
    ok = hasher.verify(body.password, user["password_hash"] if user else _DUMMY_HASH)
    if not (user and ok):
        _store().add_attempt("login_failed", email, ip)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password.")
    _store().clear_attempts("login_failed", email)  # a right password starts the count again
    _store().logged_in(user["id"])
    return {"access_token": make_token(user["id"]), "token_type": "bearer", "expires_in": TOKEN_HOURS * 3600}


@router.get("/me")
def me(user=Depends(current_user)):
    return public(user)
