from fastapi import APIRouter, HTTPException, status, Depends
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
import jwt
from .schemas import RegisterIn, LoginIn, TokenOut, Message,ResetPasswordIn, ForgotPasswordIn
from .db import users_col, tokens_col
from .config import JWT_SECRET, JWT_ALG, ACCESS_TOKEN_EXPIRE_MINUTES
import secrets
import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv
load_dotenv()

router = APIRouter(prefix="/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")



def create_access_token(sub: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp())
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

@router.post("/register", response_model=Message)
async def register(data: RegisterIn):
    existing = await users_col.find_one({"email": data.email})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")
    hashed = pwd_context.hash(data.password)
    doc = {
        "email": data.email,
        "password_hash": hashed,
        "created_at": datetime.utcnow()
    }
    await users_col.insert_one(doc)
    return {"detail": "Registered successfully"}

@router.post("/login", response_model=TokenOut)
async def login(data: LoginIn):
    user = await users_col.find_one({"email": data.email})
    if not user or not pwd_context.verify(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(str(user["_id"]))
    return {"access_token": token, "token_type": "bearer"}



def send_reset_email(to_email: str, token: str):
    reset_link = f"http://localhost:8000/reset-password.html?token={token}"
    msg = MIMEText(f"Click here to reset your password: {reset_link}")
    msg["Subject"] = "Password Reset Request"
    msg["From"] = SMTP_USER
    msg["To"] = to_email


    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(SMTP_USER, to_email, msg.as_string())

 

@router.post("/forgot-password", response_model=Message)
async def forgot_password(data: ForgotPasswordIn):
    user = await users_col.find_one({"email": data.email})
    if not user:
        raise HTTPException(status_code=404, detail="Email not found")

    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(minutes=15)

    await tokens_col.insert_one({
        "token": token,
        "email": data.email,
        "expires_at": expires_at
    })


    send_reset_email(data.email, token)
    return {"detail": "Password reset email sent"}


@router.post("/reset-password", response_model=Message)
async def reset_password(data: ResetPasswordIn):
    token_doc = await tokens_col.find_one({"token": data.token})
    if not token_doc:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    if token_doc["expires_at"] < datetime.utcnow():
        await tokens_col.delete_one({"_id": token_doc["_id"]})
        raise HTTPException(status_code=400, detail="Token expired")

    hashed = pwd_context.hash(data.new_password)
    await users_col.update_one(
        {"email": token_doc["email"]},
        {"$set": {"password_hash": hashed}}
    )

    await tokens_col.delete_one({"_id": token_doc["_id"]})

    return {"detail": "Password reset successfully"}