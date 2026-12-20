"""Sign up, log in, and check the token on each request."""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
import psycopg
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator

load_dotenv()

TOKEN_HOURS = 8
router = APIRouter()
bearer = HTTPBearer(auto_error=False)  # so we can answer 401 ourselves


def secret():
    key = os.getenv("JWT_SECRET", "")
    if len(key) < 32:
        raise RuntimeError("Set JWT_SECRET in .env to at least 32 random characters")
    return key


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password, password_hash):
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def make_token(user_id, company_id):
    expires = datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS)
    claims = {"sub": str(user_id), "company_id": company_id, "exp": expires}
    return jwt.encode(claims, secret(), algorithm="HS256")


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    """Returns who is asking, read from the signed token. Used by protected routes."""
    refused = HTTPException(401, "Log in first", headers={"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise refused
    try:
        claims = jwt.decode(
            credentials.credentials,
            secret(),
            algorithms=["HS256"],
            options={"require": ["sub", "company_id", "exp"]},
        )
    except jwt.InvalidTokenError:
        raise refused
    return {"user_id": int(claims["sub"]), "company_id": claims["company_id"]}


class Login(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=72)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value):
        return value.strip().lower()

    @field_validator("password")
    @classmethod
    def fits_bcrypt(cls, value):
        if len(value.encode()) > 72:  # bcrypt cannot take more
            raise ValueError("password is too long")
        return value


class Signup(Login):
    company: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=254, pattern=r"^\s*[^@\s]+@[^@\s]+\.[^@\s]+\s*$")
    password: str = Field(min_length=8, max_length=72)


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"])


@router.post("/signup", status_code=201)
def signup(body: Signup):
    """Creates a new company and its first user.

    Joining a company that already exists is not allowed here. Otherwise anyone
    could type its name and read its documents. Use add_user.py for that.
    """
    try:
        with connect() as conn:  # one transaction: both rows are saved, or neither
            company = conn.execute(
                "INSERT INTO companies (name) VALUES (%s) ON CONFLICT (name) DO NOTHING "
                "RETURNING company_id",
                (body.company.strip(),),
            ).fetchone()
            if company is None:
                raise HTTPException(409, "That company already exists")
            user_id = conn.execute(
                "INSERT INTO users (email, password_hash, company_id) VALUES (%s, %s, %s) "
                "RETURNING user_id",
                (body.email, hash_password(body.password), company[0]),
            ).fetchone()[0]
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "That email is already registered")
    return {"token": make_token(user_id, company[0])}


# Checked when the email is unknown, so both kinds of failure take the same time
UNKNOWN_USER_HASH = hash_password("no such user")


@router.post("/login")
def login(body: Login):
    with connect() as conn:
        row = conn.execute(
            "SELECT user_id, company_id, password_hash FROM users WHERE email = %s",
            (body.email,),
        ).fetchone()
    matches = check_password(body.password, row[2] if row else UNKNOWN_USER_HASH)
    if row is None or not matches:
        raise HTTPException(401, "Wrong email or password")  # never say which one
    return {"token": make_token(row[0], row[1])}
