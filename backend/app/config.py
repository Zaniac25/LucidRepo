import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing. Create backend/.env (see .env.example).")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

BACKEND_DIR = Path(__file__).resolve().parent.parent
STORAGE_DIR = BACKEND_DIR / "storage"

MAX_DOWNLOAD_BYTES = 50 * 1024 * 1024        # 50 MB ZIP file
MAX_UNCOMPRESSED_BYTES = 200 * 1024 * 1024   # 200 MB after unpacking
MAX_ENTRIES = 20_000                         # files inside the ZIP
MAX_FILE_BYTES = 5 * 1024 * 1024             # single files above 5 MB are skipped
DOWNLOAD_TIMEOUT_SECONDS = 60