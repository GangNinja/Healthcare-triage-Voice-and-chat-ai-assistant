# 🤖 AI Sales Calling Agent — Setup Guide

## ─────────────────────────────────────────────
## STEP 1: Install Python Dependencies
## ─────────────────────────────────────────────

```bash
pip install -r requirements.txt
```

## ─────────────────────────────────────────────
## STEP 2: Set Up Your Accounts (All Free Tiers)
## ─────────────────────────────────────────────

### 1. TWILIO ($15 free credit)
   - Go to: https://www.twilio.com/try-twilio
   - Sign up → Get Account SID + Auth Token
   - Buy a phone number (~$1/month, deducted from free credit)
   - Copy credentials to .env file

### 2. DEEPGRAM ($200 free credit)
   - Go to: https://console.deepgram.com/signup
   - Sign up → Create API Key
   - Copy to .env file

### 3. GROQ (100% Free)
   - Go to: https://console.groq.com
   - Sign up → Create API Key
   - Copy to .env file

### 4. GOOGLE (for Calendar + Meet)
   - Go to: https://console.cloud.google.com
   - Create new project
   - Enable "Google Calendar API"
   - Create OAuth 2.0 credentials (Desktop App)
   - Download credentials.json → save as data/google_credentials.json

### 5. GMAIL (for email summaries)
   - Go to Google Account → Security → 2-Step Verification (enable)
   - Then → App Passwords → Generate password for "Mail"
   - Copy to .env file

## ─────────────────────────────────────────────
## STEP 3: Configure Your .env File
## ─────────────────────────────────────────────

```bash
cp .env.example .env
# Now edit .env and fill in all values
```

## ─────────────────────────────────────────────
## STEP 4: Train Your AI
## ─────────────────────────────────────────────

1. Open `data/about_me.txt`
2. Fill in ALL sections with your info:
   - Your name and company
   - Product/service description
   - Pricing
   - Target audience
   - Objections and responses
   - Your communication style
   - FAQs and case studies

3. (Optional) Add sales scripts to `data/sales_scripts/`
4. (Optional) Add product docs to `data/knowledge_base/`

## ─────────────────────────────────────────────
## STEP 5: Set Up ngrok (for local testing)
## ─────────────────────────────────────────────

Twilio needs a public URL to reach your local server.

```bash
# Download ngrok from https://ngrok.com (free)
ngrok http 8000

# Copy the https URL (e.g. https://abc123.ngrok.io)
# Paste it as BASE_URL in your .env file
```

## ─────────────────────────────────────────────
## STEP 6: Configure Twilio Webhooks
## ─────────────────────────────────────────────

In Twilio Console → Phone Numbers → Your Number:
- Voice → Webhook (Incoming): `https://your-ngrok-url/voice/inbound`
- Status Callback: `https://your-ngrok-url/voice/status`

## ─────────────────────────────────────────────
## STEP 7: Run the Server
## ─────────────────────────────────────────────

```bash
python main.py
```

## ─────────────────────────────────────────────
## STEP 8: Open Dashboard
## ─────────────────────────────────────────────

Open your browser: http://localhost:8000/dashboard

## ─────────────────────────────────────────────
## STEP 9: Import Your Leads
## ─────────────────────────────────────────────

1. Dashboard → Import Leads → Download Template
2. Fill in your leads in the Excel file
3. Upload it back in the dashboard
4. Done! Leads are now in your CRM.

## ─────────────────────────────────────────────
## MAKING YOUR FIRST CALL
## ─────────────────────────────────────────────

- Dashboard → Outbound Calls → Enter phone & name → Start Call
- OR: Dashboard → Leads → Click the 📞 button next to any lead

## ─────────────────────────────────────────────
## HOW THE AI HANDLES CALLS
## ─────────────────────────────────────────────

INBOUND (someone calls your Twilio number):
1. AI answers with a greeting
2. Lead speaks → Deepgram transcribes → Groq AI responds
3. Edge TTS speaks the AI response back
4. Conversation continues up to 20 minutes
5. AI tries to book a Google Meet
6. After call: extracts info, scores lead, sends email summary,
   sends WhatsApp message to lead, sends you a reminder

OUTBOUND (you initiate from dashboard):
1. AI calls the lead's number
2. Same process as inbound from here

## ─────────────────────────────────────────────
## FILE STRUCTURE
## ─────────────────────────────────────────────

```
sales-calling-agent/
├── main.py              ← Start here (FastAPI server)
├── .env                 ← Your API keys (never share this)
├── config/settings.py   ← App configuration
├── agents/              ← CrewAI agents
├── crew/sales_crew.py   ← Main AI orchestration
├── tools/               ← CRM, calling, email, WhatsApp tools
├── voice/               ← STT + TTS
├── database/            ← SQLite CRM database
├── dashboard/           ← Web UI
└── data/
    ├── about_me.txt     ← Train AI here ← FILL THIS IN
    ├── sales_scripts/   ← Add your scripts here
    ├── knowledge_base/  ← Add product docs here
    └── sales_crm.db     ← Auto-created database
```

## ─────────────────────────────────────────────
## TROUBLESHOOTING
## ─────────────────────────────────────────────

- "ngrok not working": Make sure ngrok is running AND BASE_URL in .env is updated
- "Twilio not calling": Check webhook URLs in Twilio console
- "AI sounds wrong": Update data/about_me.txt and refresh knowledge base
- "No transcription": Check DEEPGRAM_API_KEY in .env
- "Email not sending": Enable Gmail App Password in Google Account security
- "Google Meet error": Re-run Google OAuth (delete data/google_token.json and restart)