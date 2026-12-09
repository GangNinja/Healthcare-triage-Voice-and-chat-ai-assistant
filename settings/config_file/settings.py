import os
from dotenv import load_dotenv

load_dotenv()

# ── Twilio ──────────────────────────────────
TWILIO_ACCOUNT_SID   = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN    = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER  = os.getenv("TWILIO_PHONE_NUMBER")
YOUR_REAL_NUMBER     = os.getenv("YOUR_REAL_NUMBER")

# ── AI / LLM ────────────────────────────────
GROQ_API_KEY         = os.getenv("GROQ_API_KEY")
GROQ_MODEL           = "llama3-70b-8192"   # Best free model on Groq
GROQ_MODEL_FAST  = "llama-3.1-8b-instant"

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
DATABASE_URL         = os.getenv("DATABASE_URL", "sqlite:///./data/sales_crm.db")
CHROMA_DB_PATH       = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")

# ── Call Settings ───────────────────────────
MAX_CALL_DURATION_SECONDS = 20 * 60   # 20 minutes
WORKING_HOURS_START       = 9         # 9 AM
WORKING_HOURS_END         = 18        # 6 PM
MEETING_DURATION_MINUTES  = 30        # Default Google Meet duration

# ── Lead Scoring Weights ────────────────────
SCORING_WEIGHTS = {
    "interest_shown":      30,   # Max 30 pts - most important
    "budget_mentioned":    20,   # Max 20 pts
    "decision_maker":      20,   # Max 20 pts
    "timeline_clear":      15,   # Max 15 pts
    "meeting_accepted":    15,   # Max 15 pts
}
# Total = 100 pts → converted to /10 score