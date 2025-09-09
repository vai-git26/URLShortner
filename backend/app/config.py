import os


MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "url_shortener")
JWT_SECRET = os.getenv("JWT_SECRET", "change-me-please")
JWT_ALG = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
BASE_SHORT_URL = os.getenv("BASE_SHORT_URL", "http://localhost:8000/s")  # used by frontend display
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")  # CORS
