# 🏥 Medical Voice Triage Assistant — Advanced AI Healthcare Pipeline

## 🏥 Project Overview
The **Medical Voice Triage Assistant** is a safety-first, hybrid AI system designed to handle conversational medical symptom reporting via phone calls. Originally evolved from a sales calling agent, it now features a robust healthcare-specific architecture grounded in curated medical knowledge.

---

## 🚀 Key Features
- **Real-Time Voice Interface**: Powered by Twilio and Deepgram for high-quality, low-latency telephony and STT.
- **Hybrid Retrieval System**: Combines lexical (BM25) and semantic (Sentence Transformer) matching to ground AI responses in verified medical data.
- **Safety-First Routing**: Immediate escalation for emergency red-flag symptoms (chest pain, breathing difficulty, etc.).
- **Strict Non-Diagnostic Policy**: Enforces conservative, grounded guidance without providing clinical diagnoses.
- **Dataset-First Strategy**: Prioritizes local medical CSV knowledge over general LLM knowledge to prevent hallucination.
- **Intelligent CRM**: Tracks patient triage history, risk levels, and follow-up requirements.

---

## 🛠️ Tech Stack & Analysis
- **Core Framework**: FastAPI (Python 3.11+)
- **LLM Engine**: Groq (Llama 3.1 8B/70B) — Fallback layer only.
- **Retrieval Engine**: BM25 + `all-MiniLM-L6-v2` Sentence Transformers.
- **Telephony**: Twilio Voice (TwiML)
- **STT**: Deepgram (Real-time transcription)
- **TTS**: Edge TTS (`en-US-GuyNeural`)
- **Database**: SQLAlchemy + SQLite (Patient & Call Records)

---

## 📂 Project Structure (Deep Analysis)

```
medical-triage-agent/
├── main.py                 ← Core FastAPI server & Triage Routing Logic
├── config/settings.py      ← Thresholds (HEALTH_CONFIDENCE_THRESHOLD) & Configs
├── tools/
│   ├── medical_dataset_tools.py ← Hybrid Retrieval & CSV Consolidation logic
│   ├── call_tools.py       ← Twilio TwiML & Call Control
│   └── rag_tools.py        ← Additional knowledge base retrieval
├── database/
│   ├── models.py           ← HealthcareLeadProfile & CallLog schemas
│   └── db.py               ← SQLAlchemy initialization
├── data/
│   ├── medical_master_dataset.csv ← Consolidated source of truth (Consolidated from 6 medical CSVs)
│   └── chromadb/           ← Vector storage for unstructured knowledge
└── voice/
    └── stt.py              ← Deepgram STT integration
```

---

## 🏥 Triage Interaction Flow

1. **Voice Input**: User describes symptoms over the phone.
2. **Intent Classification**: System checks for **EMERGENCY** (immediate escalation) or **APPOINTMENT** requests.
3. **Hybrid Retrieval**:
   - **BM25**: Matches exact symptom keywords.
   - **Semantic Search**: Understands paraphrased symptoms.
   - **Score Fusion**: `0.6 * BM25 + 0.4 * Semantic`
4. **Response Generation**:
   - **Dataset Match**: If confidence > threshold, use verified CSV data.
   - **LLM Fallback**: If dataset coverage is low, Groq generates a response grounded *only* in retrieved top-k results.
5. **Safety Guard**: Any response includes a medical disclaimer and a "No Diagnosis" constraint.

---

## 🔧 Setup & Installation

### 1. Environment Setup
```bash
# Fix broken virtual environment
rm -r .venv
python -m venv .venv
.\.venv\Scripts\Activate
pip install -r requirements.txt
```

### 2. Configuration (`.env`)
Fill in your credentials for:
- **TWILIO**: SID, Token, and Phone Number.
- **DEEPGRAM**: API Key.
- **GROQ**: API Key.
- **NGROK**: Set `BASE_URL` to your public ngrok URL.

### 3. Initialize & Run
```bash
python main.py
```
The server will automatically consolidate the medical datasets into `data/medical_master_dataset.csv` on first startup.

---

## ⚠️ Disclaimer
This system is an **academic AI prototype** and is **not** a licensed medical tool. It should not be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult a healthcare professional for medical concerns.
