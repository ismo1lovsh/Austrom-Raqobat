import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DATA = ROOT / "data"
UPLOADS = DATA / "uploads"
DB_PATH = Path(os.getenv("DB_PATH", DATA / "app.db"))
MODEL_PATH = ROOT / "ml" / "model.joblib"
METRICS_PATH = ROOT / "ml" / "metrics.json"

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")

VOICELAB_API_KEY = os.getenv("VOICELAB_API_KEY", "").strip()
VOICELAB_VOICE_ID = os.getenv("VOICELAB_VOICE_ID", "").strip()
VOICELAB_BASE = os.getenv("VOICELAB_BASE", "https://api.voicelab.uz").rstrip("/")
VOICELAB_MODEL = (os.getenv("VOICELAB_MODEL") or os.getenv("MODEL_ID") or "").strip()  # masalan: lison-v2

# MChJ uchun ichki javob muddati (soat). Demo sozlamasi — qonuniy muddat emas.
BIZ_JAVOB_SOAT = int(os.getenv("BIZ_JAVOB_SOAT", "72"))
HUDUDIY_BOSHQARMA = "Raqobat qo'mitasi Toshkent shahar hududiy boshqarmasi"

# OneID (sso.egov.uz). Bo'sh bo'lsa — demo rejim (sintetik profil).
ONEID_URL = os.getenv("ONEID_URL", "https://sso.egov.uz/sso/oauth/Authorization.do")
ONEID_CLIENT_ID = os.getenv("ONEID_CLIENT_ID", "").strip()
ONEID_SECRET = os.getenv("ONEID_SECRET", "").strip()
ONEID_SCOPE = os.getenv("ONEID_SCOPE", "myportal")
ONEID_REDIRECT = os.getenv("ONEID_REDIRECT", "http://127.0.0.1:8000/api/auth/oneid/callback")
