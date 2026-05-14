from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = BASE_DIR / "uploads" / "reports"

DATABASE_URL = f"sqlite:///{DATA_DIR / 'familyhealth.db'}"

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

OCR_LANG = "ch"
OCR_USE_ANGLE_CLS = True

CORS_ORIGINS = ["*"]

HOST = "0.0.0.0"
PORT = 8001

FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist"
