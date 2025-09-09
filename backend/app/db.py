from motor.motor_asyncio import AsyncIOMotorClient
from .config import MONGO_URI, MONGO_DB

client = AsyncIOMotorClient(MONGO_URI)
db = client[MONGO_DB]
users_col = db["users"]
urls_col = db["urls"]
tokens_col = db["tokens"]


async def ensure_indexes():
    # Unique email for users
    await users_col.create_index("email", unique=True)
    # Unique short_code for urls
    await urls_col.create_index("short_code", unique=True)
    # Owner + created_at for analytics
    await urls_col.create_index([("owner_id", 1), ("created_at", -1)])
