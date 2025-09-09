from datetime import datetime, timedelta
from bson import ObjectId
import secrets

from .db import tokens_col  

# Generate and store token
async def create_token(email: str, token_type: str = "verify", ttl_minutes: int = 30):
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(minutes=ttl_minutes)

    doc = {
        "email": email,
        "token": token,
        "type": token_type,
        "expires_at": expires_at,
        "used": False
    }
    await tokens_col.insert_one(doc)
    return token

async def use_token(token: str, token_type: str = "verify"):
    doc = await tokens_col.find_one({"token": token, "type": token_type, "used": False})
    if not doc:
        return None
    if doc["expires_at"] < datetime.utcnow():
        return None
    # mark as used
    await tokens_col.update_one({"_id": doc["_id"]}, {"$set": {"used": True}})
    return doc["email"]
