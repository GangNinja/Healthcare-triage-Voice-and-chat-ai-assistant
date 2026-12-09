import os
from dotenv import load_dotenv

load_dotenv(override=True)
from pydantic import SecretStr


def require_env(name: str) -> str:
    """Return the environment variable or raise a clear RuntimeError."""
    val = os.getenv(name)
    if not val:
        raise RuntimeError(
            f"Environment variable {name} not set — copy .env.example to .env and fill it"
        )
    # Strip any potential whitespace or trailing comments if they weren't handled by load_dotenv
    if "#" in val and not val.startswith("#"):
        val = val.split("#")[0]
    return val.strip()

# ── Twilio ──────────────────────────────────
# Required Twilio credentials/numbers — fail fast if missing
TWILIO_ACCOUNT_SID   = require_env("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN    = require_env("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER  = require_env("TWILIO_PHONE_NUMBER")
YOUR_REAL_NUMBER     = require_env("YOUR_REAL_NUMBER")

# ── AI / LLM ────────────────────────────────
_groq_api_key_raw = os.getenv("GROQ_API_KEY")
GROQ_API_KEY = SecretStr(_groq_api_key_raw) if _groq_api_key_raw is not None else None
GROQ_MODEL           = "llama-3.1-8b-instant"   # Updated to supported model

# ── Speech ──────────────────────────────────
DEEPGRAM_API_KEY     = os.getenv("DEEPGRAM_API_KEY")
TTS_VOICE            = "en-US-GuyNeural"   # Edge TTS natural male voice
# Other nice voices:
# "en-US-JennyNeural"     -> Natural female
# "en-US-AriaNeural"      -> Professional female
# "en-GB-RyanNeural"      -> British male
# "en-IN-NeerjaNeural"    -> Indian female

# ── Google ──────────────────────────────────
GOOGLE_CLIENT_ID     = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI  = os.getenv("GOOGLE_REDIRECT_URI")
GOOGLE_CALENDAR_ID   = os.getenv("GOOGLE_CALENDAR_ID", "primary")

# ── Email ───────────────────────────────────
GMAIL_ADDRESS        = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD   = os.getenv("GMAIL_APP_PASSWORD")
SUMMARY_RECIPIENT    = os.getenv("SUMMARY_RECIPIENT_EMAIL")

# ── WhatsApp ────────────────────────────────
WHATSAPP_FROM        = os.getenv("WHATSAPP_FROM")
YOUR_WHATSAPP        = os.getenv("YOUR_WHATSAPP")

# ── App ─────────────────────────────────────
APP_HOST             = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT             = int(os.getenv("APP_PORT", 8000))
BASE_URL             = os.getenv("BASE_URL", "http://localhost:8000")
DATABASE_URL         = os.getenv("DATABASE_URL", "sqlite:///./data/healthcare_triage.db")
CHROMA_DB_PATH       = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
try:
    HEALTH_CONFIDENCE_THRESHOLD = float(os.getenv("HEALTH_CONFIDENCE_THRESHOLD", "0.75"))
except ValueError:
    HEALTH_CONFIDENCE_THRESHOLD = 0.75
HEALTH_CONFIDENCE_THRESHOLD = max(0.0, min(1.0, HEALTH_CONFIDENCE_THRESHOLD))

# ── Call Settings ───────────────────────────
MAX_CALL_DURATION_SECONDS = 20 * 60   # 20 minutes
WORKING_HOURS_START       = 9         # 9 AM
WORKING_HOURS_END         = 18        # 6 PM
MEETING_DURATION_MINUTES  = 30        # Default Google Meet duration

SEVERITY_WEIGHTS = {
    "red_flags":           40,   # Breathing, chest pain, stroke
    "symptom_severity":    30,   # Level of distress/pain
    "duration":            15,   # Persistent vs acute
    "history_risk":        15,   # Existing conditions
}
# Total = 100 pts → converted to /10 score
