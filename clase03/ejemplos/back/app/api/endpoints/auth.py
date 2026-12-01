import logging
import jwt
import bcrypt
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

PUBLIC_PATH=os.getenv("PUBLIC_PATH", "public.pem")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
with open(PUBLIC_PATH, "rb") as f:
    PUBLIC_KEY = f.read()

def decode_token(token: str):
    try:
        return jwt.decode(token, PUBLIC_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None