from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import RedirectResponse
from bson import ObjectId
from datetime import datetime, timedelta
import secrets
import string
from .db import urls_col
from .deps import get_current_user_id
from .schemas import ShortenIn, UrlListOut, UrlItem, Message
from .config import BASE_SHORT_URL

router = APIRouter(tags=["urls"])

ALPHABET = string.ascii_letters + string.digits

async def generate_code(length: int = 7) -> str:

    for _ in range(10):
        code = "".join(secrets.choice(ALPHABET) for _ in range(length))
        exists = await urls_col.find_one({"short_code": code}, {"_id": 1})
        if not exists:
            return code
    return "".join(secrets.choice(ALPHABET) for _ in range(length + 2))

@router.post("/shorten", response_model=UrlItem)
async def create_short_url(data: ShortenIn, user_id: str = Depends(get_current_user_id)):
    now = datetime.utcnow()
    expires_at = now + timedelta(days=data.expiry_days) if data.expiry_days else None
    code = await generate_code()
    doc = {
        "original_url": str(data.original_url),
        "short_code": code,
        "owner_id": ObjectId(user_id),
        "click_count": 0,
        "created_at": now,
        "expires_at": expires_at
    }
    res = await urls_col.insert_one(doc)
    return UrlItem(
        id=str(res.inserted_id),
        original_url=doc["original_url"],
        short_code=code,
        short_url=f"{BASE_SHORT_URL}/{code}",
        click_count=0,
        created_at=now,
        expires_at=expires_at
    )

@router.get("/my", response_model=UrlListOut)
async def list_my_urls(user_id: str = Depends(get_current_user_id)):
    items = []
    async for u in urls_col.find({"owner_id": ObjectId(user_id)}).sort("created_at", -1):
        items.append(UrlItem(
            id=str(u["_id"]),
            original_url=u["original_url"],
            short_code=u["short_code"],
            short_url=f"{BASE_SHORT_URL}/{u['short_code']}",
            click_count=u.get("click_count", 0),
            created_at=u["created_at"],
            expires_at=u.get("expires_at")
        ))
    return {"urls": items}

@router.delete("/{id}", response_model=Message)
async def delete_url(id: str, user_id: str = Depends(get_current_user_id)):
    try:
        _id = ObjectId(id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid id")
    result = await urls_col.delete_one({"_id": _id, "owner_id": ObjectId(user_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"detail": "Deleted"}


@router.get("/s/{code}")
async def redirect(code: str):
    doc = await urls_col.find_one({"short_code": code})
    if not doc:
        raise HTTPException(status_code=404, detail="Short URL not found")
    # Check expiry
    expires_at = doc.get("expires_at")
    now = datetime.utcnow()
    if expires_at and now >= expires_at:
        # 410 Gone to indicate expired
        return Response(content="URL expired", status_code=status.HTTP_410_GONE, media_type="text/plain")
    # Increment click count
    await urls_col.update_one({"_id": doc["_id"]}, {"$inc": {"click_count": 1}})
    return RedirectResponse(url=doc["original_url"], status_code=307)