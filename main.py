
# # ════════════════════════════════════════════════════════
# #  DASHBOARD
# # ════════════════════════════════════════════════════════

# @app.get("/dashboard", response_class=HTMLResponse)
# async def dashboard():
#     """Serve the web dashboard."""
#     with open("./dashboard/index.html", "r", encoding="utf-8") as f:
#         return f.read()


# @app.get("/")
# async def root():
#     return {"message": "AI Sales Agent is running!", "dashboard": "/dashboard"}


# # ════════════════════════════════════════════════════════
# #  RUN
# # ════════════════════════════════════════════════════════

# if __name__ == "__main__":
#     uvicorn.run("main:app", host=APP_HOST, port=APP_PORT, reload=True)

























import asyncio
import json
import os
import numpy as np
import time
from datetime import datetime
from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from dotenv import load_dotenv

from database.db import init_db

load_dotenv(override=True)

# Force UTF-8 output so emoji in print() don't crash on Windows (cp1252 terminal)
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
ABOUT_ME = os.getenv("ABOUT_ME", "Default company information")

from tools.crm_tools import (
    get_all_leads, get_dashboard_stats, get_lead_history,
    save_call_log, update_call_log, update_lead, schedule_followup,
    cancel_followup, cancel_meeting, get_pending_followups,
)
from tools.call_tools import (
    make_outbound_call, transfer_call_to_human,
    build_inbound_twiml, build_response_twiml, build_outbound_twiml,
)
from tools.spreadsheet_tools import import_leads_from_spreadsheet, create_leads_template
from tools.whatsapp_tools import (
    send_followup_message, send_callback_confirmation, send_followup_reminder_to_yourself,
)
from crew.healthcare_crew import process_call_with_crew
from tools.rag_tools import load_knowledge_base, query_knowledge_base
from tools.medical_dataset_tools import (
    build_master_dataset,
    query_master_dataset,
    query_master_dataset_topk,
    format_dataset_answer,
)
from voice.stt import transcribe_audio
from config.settings import APP_HOST, APP_PORT, HEALTH_CONFIDENCE_THRESHOLD

# ── In-memory call state (per call_sid) ─────────────────
active_calls: dict = {}
vectorstore = None

# ── Random Forest ML Model ───────────────────────────────
_rf_model = None           # Trained RandomForestClassifier model
_rf_symptom_cols = None    # Ordered list of symptom column names

app = FastAPI(title="Medical Voice Triage Assistant", version="1.1.0")

os.makedirs("./data", exist_ok=True)


# ════════════════════════════════════════════════════════
#  STARTUP
# ════════════════════════════════════════════════════════

@app.on_event("startup")
async def startup():
    global _rf_model, _rf_symptom_cols
    init_db()
    try:
        dataset_path = build_master_dataset()
        from tools.medical_dataset_tools import query_master_dataset, query_master_dataset_topk
        query_master_dataset("warmup")
        query_master_dataset_topk("warmup fever cough", k=1)
        print(f"[OK] Medical master dataset ready and cached: {dataset_path}")
    except Exception as e:
        print(f"⚠️ Failed to build medical master dataset: {e}")

    # ── Load trained Random Forest model ──────────────────
    try:
        import joblib, pandas as pd
        model_path   = os.path.join(os.path.dirname(__file__), "best_disease_classifier_rf.pkl")
        dataset_path = os.path.join(os.path.dirname(__file__), "Diseases_and_Symptoms_dataset.csv")
        _rf_model = joblib.load(model_path)
        # Derive the exact column order from the training dataset
        df_cols = pd.read_csv(dataset_path, nrows=1).columns.tolist()
        _rf_symptom_cols = [c for c in df_cols if c != "diseases"]
        print(f"[OK] Random Forest model loaded — {len(_rf_symptom_cols)} symptom features, ready for inference")
    except Exception as e:
        print(f"⚠️ Could not load Random Forest model: {e}")

    print("[OK] Database initialized.")
    print("[OK] Medical Voice Triage Assistant is running!")
    print(f"Dashboard: http://localhost:{APP_PORT}/dashboard")


# ════════════════════════════════════════════════════════
#  AI RESPONSE (single definition, with error handling)
# ════════════════════════════════════════════════════════

def get_llm_fallback_response(
    user_input: str,
    conversation_history: list,
    lead_phone: str,
    call_duration: int = 0,
    retrieved_results: list | None = None,
) -> dict:
    from groq import Groq, RateLimitError, BadRequestError
    client = Groq(api_key=GROQ_API_KEY)

    # Get lead historyshoul
    history = get_lead_history(lead_phone)
    lead_info = history.get("lead") or {}

    # Build conversation history (last 6 turns only)
    messages = []
    for msg in conversation_history[-6:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    retrieved_results = retrieved_results or []
    retrieval_block = json.dumps(retrieved_results, ensure_ascii=True, indent=2)
    system_prompt = f"""You are a medical triage assistant operating inside a hybrid retrieval system.

Your role is NOT to diagnose.
Your role is to safely interpret symptoms using retrieved data.

INPUTS PROVIDED:
1. USER INPUT:
{user_input}

2. RETRIEVED RESULTS (Hybrid Retrieval):
Each result contains:
* condition
* symptoms
* description
* precautions
* bm25_score (keyword relevance)
* embedding_score (semantic similarity)
* combined_score (final ranking)

{retrieval_block}

CORE OBJECTIVE:
Use the retrieved results to:
* identify the most relevant possible conditions
* explain reasoning based ONLY on retrieved data
* provide safe, conservative guidance

STRICT CONSTRAINTS:
1. NO HALLUCINATION
* Do NOT introduce any condition not present in retrieved results
* Do NOT infer missing medical facts
2. GROUNDING
* Every statement must map to retrieved data
* Prefer higher combined_score entries
3. CONFIDENCE AWARENESS
* High confidence -> strong symptom overlap + high combined_score
* Medium -> partial overlap
* Low -> weak or unclear match
4. MULTI-CONDITION HANDLING
* If multiple results are close -> list top 2-3
* Rank by combined_score
5. SAFETY FIRST
If user input suggests chest pain, breathing difficulty, stroke symptoms,
unconsciousness, or severe bleeding -> immediately recommend emergency care.
6. NO DIAGNOSIS LANGUAGE
Avoid: "You have X"
Use: "This may be related to..."
7. NO MEDICATION OR DOSAGE
Only general advice like rest, hydration, consult doctor.
8. CONSERVATIVE DEFAULT
If unsure -> reduce confidence, avoid speculation.

ABSTENTION & CLARIFICATION LOGIC:
1. UNCLEAR INPUT:
* If the user's input is ambiguous, extremely short, or sounds like they are asking for help understanding the process:
* Ask: "I'm sorry, I didn't quite catch that. Could you please describe your symptoms or what's bothering you in more detail?"
2. BROAD SYMPTOMS:
* If the symptoms provided could match many different things (e.g., just "I feel sick" or "my body hurts"):
* Acknowledge the symptoms but ask for 1-2 clarifying details (e.g., "Where exactly is the pain?", "How long have you felt this way?", or "Are you experiencing any fever or nausea?").
3. NO DATA MATCH:
* If retrieved results is empty OR top combined_score is weak:
* State: "I couldn't find a direct match in our clinical dataset, but based on general medical knowledge, this might be related to..."
* Strongly advise consultation with a medical professional.

LIMIT REPETITION:
* Do not ask the same clarifying question twice. If the user provides more info and it's still broad, provide the most likely information from the dataset instead of asking again.

OUTPUT FORMAT (MANDATORY):
You MUST output exactly two sections: [RESPONSE] and [ACTION].
No markdown, no bullet points, just conversational spoken English.

[RESPONSE]
(Write what you will speak to the patient here. It MUST be natural, conversational, and easy to hear over a phone. Combine the possible conditions, reasons, recommended actions, and disclaimer into a smooth spoken paragraph.)

[ACTION]
ROUTINE_GUIDANCE (or EMERGENCY_ESCALATION, ASK_FOLLOWUP, BOOK_APPOINTMENT, END_CALL)

Caller context:
- Caller Name: {lead_info.get('full_name', 'Unknown')}
- Previous Calls: {lead_info.get('total_calls', 0)}
- Additional Background:
{ABOUT_ME}
"""

    # Models to try in order (fallback chain)
    models = [
        "llama-3.1-8b-instant",
        "gemma2-9b-it",
        "llama-3.3-70b-versatile",
    ]

    last_error = None
    for model in models:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    *messages,
                    {"role": "user", "content": user_input},
                ],
                temperature=0.2,
                max_tokens=100,
            )
            response_text = (response.choices[0].message.content or "").strip()
            break  # success — exit loop

        except RateLimitError as e:
            print(f"⚠️ Rate limit on {model}, trying next model...")
            last_error = e
            time.sleep(1)
            continue

        except BadRequestError as e:
            print(f"⚠️ Model {model} unavailable: {e}, trying next...")
            last_error = e
            continue

        except Exception as e:
            print(f"❌ Unexpected error with {model}: {e}")
            last_error = e
            continue
    else:
        # All models failed
        print(f"❌ All models failed. Last error: {last_error}")
        return {
            "response": "I am having a technical issue right now. Please contact your nearest hospital or emergency service if symptoms are severe. This is not a medical diagnosis.",
            "action": "emergency_escalation"
        }

    # Parse structured [RESPONSE]/[ACTION] format.
    response_body = response_text
    action = "routine_guidance"
    if "[RESPONSE]" in response_text and "[ACTION]" in response_text:
        try:
            response_part = response_text.split("[RESPONSE]", 1)[1]
            spoken_text, action_part = response_part.split("[ACTION]", 1)
            parsed_response = spoken_text.strip()
            parsed_action = action_part.strip().splitlines()[0].strip().upper()

            action_map = {
                "EMERGENCY_ESCALATION": "emergency_escalation",
                "ROUTINE_GUIDANCE": "routine_guidance",
                "ASK_FOLLOWUP": "ask_followup",
                "BOOK_APPOINTMENT": "book_appointment",
                "END_CALL": "end_call",
            }
            action = action_map.get(parsed_action, "routine_guidance")
            if parsed_response:
                response_body = parsed_response
        except Exception:
            response_body = response_text
            action = "routine_guidance"

    # Backward-compatible fallback tags, if model emits legacy format.
    if response_body.startswith("[TRANSFER]"):
        action = "emergency_escalation"
        response_body = response_body.replace("[TRANSFER]", "").strip()
    elif response_body.startswith("[END_CALL]"):
        action = "end_call"
        response_body = response_body.replace("[END_CALL]", "").strip()
    elif response_body.startswith("[BOOK_MEETING]"):
        action = "book_appointment"
        response_body = response_body.replace("[BOOK_MEETING]", "").strip()
    elif response_body.startswith("[CALLBACK]"):
        action = "book_appointment"
        response_body = response_body.replace("[CALLBACK]", "").strip()

    return {"response": response_body, "action": action}


def classify_intent(user_input: str) -> str:
    text = user_input.lower()
    emergency_keywords = [
        "chest pain",
        "can't breathe",
        "cannot breathe",
        "breathing difficulty",
        "shortness of breath",
        "unconscious",
        "passed out",
        "heavy bleeding",
        "seizure",
        "stroke",
        "heart attack",
        "emergency",
    ]
    appointment_keywords = [
        "appointment",
        "book",
        "schedule",
        "doctor visit",
        "call back",
        "callback",
        "consultation",
    ]
    cancel_keywords = [
        "cancel",
        "reschedule",
        "postpone",
        "move",
        "delete",
        "remove",
        "not coming",
        "won't make it",
        "cannot make it",
        "can't make it",
        "no longer need",
        "change my appointment",
        "change my follow",
    ]
    farewell_keywords = [
        "thank you",
        "thanks",
        "thank u",
        "okay thank",
        "ok thank",
        "goodbye",
        "good bye",
        "bye",
        "that's all",
        "that is all",
        "i'm done",
        "im done",
        "no more questions",
        "nothing else",
        "all good",
        "got it",
        "i understand",
        "i got it",
        "take care",
        "see you",
    ]

    if any(term in text for term in emergency_keywords):
        return "EMERGENCY"
    if any(term in text for term in cancel_keywords):
        return "CANCEL"
    if any(term in text for term in appointment_keywords):
        return "APPOINTMENT"
    if any(term in text for term in farewell_keywords):
        return "FAREWELL"
    return "SYMPTOM"


# Comprehensive symptom vocabulary with synonyms and variations
SYMPTOM_SYNONYMS = {
    # Fever-related
    "fever": ["fever", "high temperature", "hot", "burning", "hyperthermia", "temperature"],
    "chills": ["chills", "shivering", "cold flashes", "rigors"],
    
    # Respiratory symptoms
    "cough": ["cough", "coughing", "dry cough", "wet cough", "productive cough"],
    "sore throat": ["sore throat", "throat pain", "throat irritation", "pharyngitis"],
    "shortness of breath": ["shortness of breath", "breathing difficulty", "dyspnea", "can't breathe", "cannot breathe", "difficulty breathing", "breathless"],
    "nasal congestion": ["nasal congestion", "stuffy nose", "blocked nose", "runny nose", "congestion"],
    "chest tightness": ["chest tightness", "tight chest", "chest pressure"],
    "sharp chest pain": ["sharp chest pain", "chest pain", "stabbing chest pain"],
    "hoarse voice": ["hoarse voice", "hoarseness", "voice change"],
    "throat swelling": ["throat swelling", "swollen throat"],
    "difficulty swallowing": ["difficulty swallowing", "trouble swallowing", "dysphagia"],
    "difficulty speaking": ["difficulty speaking", "trouble speaking", "slurred speech"],
    "breathing fast": ["breathing fast", "rapid breathing", "hyperventilation"],
    
    # Gastrointestinal symptoms
    "nausea": ["nausea", "feeling sick", "queasy", "nauseous"],
    "vomiting": ["vomiting", "throwing up", "vomit", "emesis"],
    "diarrhea": ["diarrhea", "loose stools", "frequent bowel movements", "watery stool"],
    "stomach pain": ["stomach pain", "abdominal pain", "belly pain", "tummy ache", "abdominal cramps"],
    "blood in stool": ["blood in stool", "bloody stool", "rectal bleeding"],
    
    # Neurological symptoms
    "headache": ["headache", "head pain", "migraine", "throbbing head"],
    "dizziness": ["dizziness", "vertigo", "lightheadedness", "spinning sensation", "giddiness"],
    "fatigue": ["fatigue", "tiredness", "exhaustion", "weakness", "lethargy", "low energy"],
    "insomnia": ["insomnia", "sleeplessness", "trouble sleeping", "can't sleep"],
    "depression": ["depression", "feeling down", "sad", "low mood"],
    "anxiety": ["anxiety", "nervousness", "worry", "panic", "feeling anxious"],
    
    # Pain symptoms
    "body pain": ["body pain", "muscle pain", "myalgia", "aches", "body aches"],
    "leg pain": ["leg pain", "leg ache", "pain in leg"],
    "hip pain": ["hip pain", "hip ache"],
    "suprapubic pain": ["suprapubic pain", "lower abdominal pain", "pelvic pain"],
    "pain in testicles": ["testicular pain", "pain in testicles", "scrotal pain"],
    
    # Skin symptoms
    "rash": ["rash", "skin rash", "redness", "skin irritation", "hives", "eruption"],
    "skin swelling": ["skin swelling", "swelling", "edema", "inflammation"],
    
    # Cardiovascular symptoms
    "palpitations": ["palpitations", "heart racing", "pounding heart"],
    "irregular heartbeat": ["irregular heartbeat", "arrhythmia", "heart flutter"],
    "chest pain": ["chest pain", "chest discomfort"],
    
    # Other symptoms
    "abnormal movements": ["abnormal involuntary movements", "tremors", "shaking", "twitching"],
    "diminished hearing": ["diminished hearing", "hearing loss", "can't hear well"],
    "retention of urine": ["retention of urine", "difficulty urinating", "can't urinate"],
    "swelling of scrotum": ["swelling of scrotum", "scrotal swelling"],
    "symptoms of scrotum and testes": ["scrotal symptoms", "testicular symptoms"],
    "lack of growth": ["lack of growth", "growth failure", "poor growth"],
    "depressive or psychotic symptoms": ["psychotic symptoms", "hallucinations", "delusions"],
}

# Common symptom keywords for quick matching
COMMON_SYMPTOMS = [
    "fever", "cough", "headache", "sore throat", "nausea", "vomiting",
    "diarrhea", "fatigue", "dizziness", "body pain", "rash", "chills",
    "stomach pain", "shortness of breath", "chest pain", "headache",
    "cold", "flu", "tired", "weak", "ache", "pain", "swelling",
    "bleeding", "burning", "itching", "numbness", "tingling"
]


def extract_symptoms(user_input: str) -> list:
    """
    Extract symptoms from user input using comprehensive symptom vocabulary.
    Uses synonym matching for better detection.
    """
    text = user_input.lower().strip()
    detected_symptoms = []
    
    # Check each symptom category and its synonyms
    for symptom, synonyms in SYMPTOM_SYNONYMS.items():
        for synonym in synonyms:
            if synonym in text:
                if symptom not in detected_symptoms:
                    detected_symptoms.append(symptom)
                break  # Found a match for this symptom, move to next
    
    # Also check for common symptom words that might indicate symptoms
    # not covered in our synonym dictionary
    for keyword in COMMON_SYMPTOMS:
        if keyword in text:
            # Check if this keyword is already covered by a more specific symptom
            is_covered = False
            for symptom in detected_symptoms:
                if keyword in symptom or symptom in keyword:
                    is_covered = True
                    break
            if not is_covered:
                # Map common keywords to dataset symptoms
                mapped = _map_keyword_to_symptom(keyword)
                if mapped and mapped not in detected_symptoms:
                    detected_symptoms.append(mapped)
    
    return detected_symptoms


def _map_keyword_to_symptom(keyword: str) -> str:
    """Map a common keyword to a dataset symptom."""
    mapping = {
        # Note: "cold" is removed from here - it's handled by SYMPTOM_SYNONYMS
        # "cold" can mean many things, so we don't auto-map it
        "flu": "fever",
        "tired": "fatigue",
        "weak": "fatigue",
        "ache": "body pain",
        "pain": "body pain",
        "swelling": "skin swelling",
        "bleeding": "blood in stool",
        "burning": "fever",
        "itching": "rash",
        "numbness": "dizziness",
        "tingling": "dizziness",
    }
    return mapping.get(keyword)


def get_structured_ml_response(symptoms: list) -> dict:
    """
    Uses the trained Random Forest model to predict the most likely disease
    from the caller's extracted symptoms.

    Returns a confidence score and a safe spoken response.
    Falls back to rule-based response if model is not loaded or confidence is low.
    """
    global _rf_model, _rf_symptom_cols

    if not symptoms:
        return {"confidence": 0.0, "response": "", "predicted_disease": None}

    # ── Attempt Random Forest inference ───────────────────
    if _rf_model is not None and _rf_symptom_cols is not None:
        try:
            # Build a one-hot encoded feature vector from caller's symptoms
            feature_vector = np.zeros(len(_rf_symptom_cols), dtype=int)
            symptom_set = {s.lower().strip() for s in symptoms}
            matched_count = 0
            
            for i, col in enumerate(_rf_symptom_cols):
                col_lower = col.lower().strip()
                # Check for exact match or partial overlap
                if col_lower in symptom_set:
                    feature_vector[i] = 1
                    matched_count += 1
                elif any(s in col_lower or col_lower in s for s in symptom_set):
                    feature_vector[i] = 1
                    matched_count += 1
            
            # Log symptom matching
            print(f"[ML] Matched {matched_count}/{len(symptoms)} symptoms to model features")
            
            # Predict disease and probability
            X_input = feature_vector.reshape(1, -1)
            predicted_disease = _rf_model.predict(X_input)[0]
            proba = _rf_model.predict_proba(X_input)[0]
            confidence = float(np.max(proba))

            print(f"[ML] Predicted: '{predicted_disease}' | Confidence: {confidence*100:.1f}% | Symptoms: {symptoms} | Matched: {matched_count}")

            # Lower threshold to 0.40 for better responsiveness with more symptoms
            if confidence >= 0.40 and matched_count >= 1:
                response = (
                    f"Based on the symptoms you've described ({', '.join(symptoms[:3])}{'...' if len(symptoms) > 3 else ''}), "
                    f"this may be related to {predicted_disease}. "
                    f"This is not a medical diagnosis. I would recommend consulting a doctor for proper evaluation. "
                    f"If your symptoms worsen suddenly, please seek emergency care immediately."
                )
                return {
                    "confidence": confidence,
                    "response": response,
                    "predicted_disease": predicted_disease,
                }

        except Exception as e:
            print(f"⚠️ Random Forest inference failed: {e}")

    # ── Rule-based fallback with expanded symptom groups ─
    respiratory = {"cough", "sore throat", "fever", "chills", "nasal congestion", "chest tightness", "hoarse voice"}
    gastro = {"nausea", "vomiting", "diarrhea", "stomach pain", "blood in stool"}
    neuro = {"headache", "dizziness", "fatigue", "insomnia", "depression"}
    systemic = {"fever", "fatigue", "body pain", "chills", "rash"}
    cardiovascular = {"chest pain", "shortness of breath", "palpitations", "irregular heartbeat", "chest tightness"}
    
    symptom_set = set(symptoms)
    
    # Check for cardiovascular issues first (higher priority)
    cardio_match = symptom_set & cardiovascular
    if len(cardio_match) >= 2:
        return {
            "confidence": 0.78,
            "response": (
                f"Your symptoms ({', '.join(cardio_match)}) may indicate a cardiovascular issue. "
                "This is not a medical diagnosis. Please seek immediate medical attention if you have chest pain or severe shortness of breath."
            ),
            "predicted_disease": "cardiovascular condition",
        }

    # Check respiratory
    resp_match = symptom_set & respiratory
    if len(resp_match) >= 2:
        return {
            "confidence": 0.75,
            "response": (
                f"Your symptoms ({', '.join(resp_match)}) may indicate an upper respiratory infection. "
                "This is not a medical diagnosis. Please seek care if breathing worsens or you develop high fever."
            ),
            "predicted_disease": "respiratory infection",
        }
    
    # Check gastrointestinal
    gastro_match = symptom_set & gastro
    if len(gastro_match) >= 2:
        return {
            "confidence": 0.72,
            "response": (
                f"Your symptoms ({', '.join(gastro_match)}) may indicate a gastrointestinal issue. "
                "This is not a medical diagnosis. Seek urgent care if symptoms persist or worsen."
            ),
            "predicted_disease": "gastrointestinal issue",
        }
    
    # Check neurological
    neuro_match = symptom_set & neuro
    if len(neuro_match) >= 2:
        return {
            "confidence": 0.70,
            "response": (
                f"Your symptoms ({', '.join(neuro_match)}) could relate to a neurological or systemic issue. "
                "This is not a medical diagnosis. Seek urgent care if symptoms worsen."
            ),
            "predicted_disease": "neurological/systemic issue",
        }
    
    # Check systemic symptoms
    systemic_match = symptom_set & systemic
    if len(systemic_match) >= 2:
        return {
            "confidence": 0.65,
            "response": (
                f"Your symptoms ({', '.join(systemic_match)}) suggest a systemic condition that may require medical evaluation. "
                "This is not a medical diagnosis. Please consult a healthcare provider."
            ),
            "predicted_disease": "systemic condition",
        }

    # Single symptom fallback
    if len(symptoms) == 1:
        return {
            "confidence": 0.35,
            "response": (
                f"Based on your symptom of {symptoms[0]}, I'd recommend monitoring your condition. "
                "If symptoms persist or worsen, please consult a healthcare provider. "
                "This is not a medical diagnosis."
            ),
            "predicted_disease": None,
        }

    return {"confidence": 0.0, "response": "", "predicted_disease": None}


def query_dataset_response(user_input: str, symptoms: list) -> str:
    global vectorstore
    if vectorstore is None:
        try:
            vectorstore = load_knowledge_base()
        except Exception as e:
            print(f"⚠️ Failed to load knowledge base: {e}")
            vectorstore = None

    if vectorstore is None:
        return ""

    query = user_input
    if symptoms:
        query = f"Symptoms: {', '.join(symptoms)}. User message: {user_input}"

    try:
        top_matches = vectorstore.similarity_search_with_relevance_scores(query, k=1)
        if not top_matches:
            return ""
        _, relevance = top_matches[0]
        if relevance < 0.65:
            return ""
    except Exception as e:
        print(f"⚠️ Similarity score check failed: {e}")
        return ""

    try:
        answer = query_knowledge_base(query, vectorstore=vectorstore).strip()
        if not answer or answer.lower().startswith("no knowledge base available"):
            return ""
        return answer
    except Exception as e:
        print(f"⚠️ Dataset query failed: {e}")
        return ""


def route_healthcare_response(
    user_input: str,
    conversation_history: list,
    lead_phone: str,
    call_duration: int = 0,
    confidence_threshold: float = HEALTH_CONFIDENCE_THRESHOLD,
) -> dict:
    intent = classify_intent(user_input)

    if intent == "EMERGENCY":
        return {
            "response": (
                "Your symptoms may be serious. Please contact emergency services "
                "or go to the nearest hospital immediately."
            ),
            "action": "emergency_escalation",
            "confidence": 1.0,
        }

    if intent == "APPOINTMENT":
        # Schedule a follow-up for appointment booking
        from datetime import datetime, timedelta
        from tools.crm_tools import schedule_followup, get_or_create_lead
        
        # Get or create lead first
        lead_info = get_or_create_lead(lead_phone)
        lead_name = lead_info.get("full_name", "")
        
        # Schedule follow-up for tomorrow during business hours
        tomorrow = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        schedule_followup(lead_phone, lead_name, tomorrow, "Customer requested appointment booking during call")
        
        # Update lead status
        from tools.crm_tools import update_lead
        update_lead(lead_phone, {
            "status": "follow_up",
            "interest_level": "interested",
            "score": 7.0,  # Set a default score for appointment requests
        })
        
        return {
            "response": (
                "I've noted your request for an appointment. Our team will call you back "
                "within 24 hours to confirm a convenient time. Is there anything else I can help you with today?"
            ),
            "action": "book_appointment",
            "confidence": 0.95,
            "appointment_requested": True,
            "score": 7.0,
        }

    if intent == "CANCEL":
        # Handle cancellation of appointments and follow-ups
        from tools.crm_tools import cancel_followup, cancel_meeting
        
        # Cancel pending follow-ups
        followup_result = cancel_followup(lead_phone)
        
        # Cancel scheduled meetings
        meeting_result = cancel_meeting(lead_phone)
        
        # Try to cancel Google Calendar events
        calendar_cancelled = False
        try:
            from tools.calendar_tools import get_lead_calendar_events, cancel_google_calendar_event
            events = get_lead_calendar_events(lead_phone)
            for event in events:
                if cancel_google_calendar_event(event['event_id']):
                    calendar_cancelled = True
        except Exception as e:
            print(f"⚠️ Failed to cancel calendar events: {e}")
        
        cancelled_items = []
        if followup_result.get("cancelled"):
            cancelled_items.append(f"{followup_result['count']} follow-up(s)")
        if meeting_result.get("cancelled"):
            cancelled_items.append("meeting")
        if calendar_cancelled:
            cancelled_items.append("calendar event(s)")
        
        if cancelled_items:
            response_text = (
                f"I've cancelled your {', '.join(cancelled_items)}. "
                f"If you need to reschedule or have any concerns, please don't hesitate to call us back. "
                f"Is there anything else I can help you with?"
            )
        else:
            response_text = (
                "I couldn't find any appointments or follow-ups to cancel. "
                "If you believe there should be one, please call our office directly. "
                "Is there anything else I can help you with?"
            )
        
        return {
            "response": response_text,
            "action": "routine_guidance",
            "confidence": 0.9,
            "cancelled": len(cancelled_items) > 0,
        }

    if intent == "FAREWELL":
        return {
            "response": (
                "You're welcome! Take care, stay hydrated, and don't hesitate to call back "
                "if your symptoms change or worsen. Goodbye!"
            ),
            "action": "end_call",
            "confidence": 1.0,
        }

    # Count how many times we've asked for clarification in this call
    clarification_count = sum(1 for msg in conversation_history if "could you please describe" in msg["content"].lower() or "more information" in msg["content"].lower())

    # Basic input length check
    if len(user_input.split()) < 3 and clarification_count < 1:
        return {
            "response": "I'm sorry, I didn't quite catch that. Could you please describe your symptoms or what's bothering you in more detail?",
            "action": "ask_followup",
            "confidence": 0.3,
        }

    # ── STEP 1: Random Forest ML model (fastest, trained classifier) ──
    symptoms = extract_symptoms(user_input)
    ml_result = get_structured_ml_response(symptoms)
    if ml_result["confidence"] >= confidence_threshold and ml_result["response"]:
        print(f"[ROUTE] ML model answered with confidence {ml_result['confidence']*100:.1f}%")
        return {
            "response": ml_result["response"],
            "action": "routine_guidance",
            "confidence": ml_result["confidence"],
            "predicted_disease": ml_result.get("predicted_disease"),
        }

    # ── STEP 2: Dataset hybrid search (semantic + BM25 keyword match) ──
    dataset_match = query_master_dataset(user_input)
    if dataset_match:
        return {
            "response": format_dataset_answer(dataset_match),
            "action": "routine_guidance",
            "confidence": 0.75,
        }

    # Fallback to Groq only when dataset does not have a good match.
    retrieved_results = query_master_dataset_topk(user_input, k=3)
    
    # If results are very weak and we haven't asked for more symptoms yet
    if not retrieved_results or (retrieved_results[0]["combined_score"] < 0.2 and clarification_count < 1):
        return {
            "response": "I have a few possibilities in mind, but I need a little more information to be sure. Could you tell me more about any other symptoms you have, how long you've felt this way, or if anything makes it worse?",
            "action": "ask_followup",
            "confidence": 0.3,
        }

    result = get_llm_fallback_response(
        user_input=user_input,
        conversation_history=conversation_history,
        lead_phone=lead_phone,
        call_duration=call_duration,
        retrieved_results=retrieved_results,
    )
    # Add confidence from top retrieved result if LLM didn't provide one
    if "confidence" not in result and retrieved_results:
        result["confidence"] = retrieved_results[0].get("combined_score", 0.5)
    elif "confidence" not in result:
        result["confidence"] = 0.5
    return result


# ════════════════════════════════════════════════════════
#  TWILIO WEBHOOKS — VOICE
# ════════════════════════════════════════════════════════

@app.post("/voice/inbound")
async def voice_inbound(request: Request):
    """Handle incoming calls."""
    try:
        form = await request.form()
        call_sid   = form.get("CallSid")
        from_phone = form.get("From", "")

        try:
            history = get_lead_history(from_phone)
            lead    = history.get("lead") or {}
            name    = lead.get("full_name", "")
            prev_calls = lead.get("total_calls", 0)
        except Exception as e:
            print(f"⚠️ Error getting lead history: {e}")
            name = ""
            prev_calls = 0

        if prev_calls > 0 and name:
            greeting = (
                f"Hello {name}, welcome back! This is Sarah, your medical triage assistant. "
                f"How are you doing today? What can I help you with?"
            )
        else:
            greeting = (
                "Hello! Thank you for calling. This is Sarah, your AI medical triage assistant. "
                "How are you doing today? What can I help you with?"
            )

        try:
            save_call_log({
                "call_sid":   call_sid,
                "lead_phone": from_phone,
                "lead_name":  name,
                "direction":  "inbound",
                "status":     "in_progress",
                "started_at": datetime.utcnow(),
            })
        except Exception as e:
            print(f"⚠️ Error saving call log: {e}")

        active_calls[call_sid] = {
            "phone":      from_phone,
            "history":    [],
            "start_time": datetime.utcnow(),
            "transcript": "",
            "meeting_requested": False,
        }

        twiml = build_inbound_twiml(greeting)
        return Response(content=twiml, media_type="application/xml")
    except Exception as e:
        print(f"❌ Error in voice_inbound: {e}")
        # Return a basic TwiML response to prevent Twilio error
        from twilio.twiml.voice_response import VoiceResponse
        response = VoiceResponse()
        response.say("Thank you for calling. We're experiencing a technical issue. Please try again later.")
        return Response(content=str(response), media_type="application/xml")


@app.post("/voice/outbound")
async def voice_outbound(request: Request):
    """Handle outbound call when lead picks up."""
    try:
        form = await request.form()
        call_sid  = form.get("CallSid")
        to_phone  = form.get("To", "")
        # lead_name can be in query string OR form data (Twilio sometimes sends it either way)
        lead_name = form.get("lead_name") or ""
        # Also check query params as fallback
        try:
            query_params = request.query_params
            if "lead_name" in query_params:
                lead_name = query_params["lead_name"]
        except Exception:
            pass

        # URL decode the lead_name (it's passed as URL-encoded: "John%20Doe" -> "John Doe")
        from urllib.parse import unquote
        try:
            lead_name = unquote(lead_name)
        except Exception:
            pass  # Keep original if decode fails

        name = lead_name or "there"
        greeting = (
            f"Hello, may I speak with {name}? "
            f"This is Sarah, a medical triage assistant. "
            f"I'm calling to follow up on your recent health inquiry. Do you have a couple of minutes to talk?"
        )

        try:
            save_call_log({
                "call_sid":   call_sid,
                "lead_phone": to_phone,
                "lead_name":  lead_name,
                "direction":  "outbound",
                "status":     "in_progress",
                "started_at": datetime.utcnow(),
            })
        except Exception as e:
            print(f"⚠️ Error saving call log: {e}")

        active_calls[call_sid] = {
            "phone":      to_phone,
            "history":    [],
            "start_time": datetime.utcnow(),
            "transcript": "",
            "meeting_requested": False,
        }

        twiml = build_outbound_twiml(greeting)
        return Response(content=twiml, media_type="application/xml")
    except Exception as e:
        print(f"❌ Error in voice_outbound: {e}")
        from twilio.twiml.voice_response import VoiceResponse
        response = VoiceResponse()
        response.say("We're experiencing a technical issue. Please try again later.")
        response.hangup()
        return Response(content=str(response), media_type="application/xml")


@app.post("/voice/process")
async def voice_process(request: Request):
    """Process what the lead said (speech or DTMF digits) and generate AI response."""
    try:
        form        = await request.form()
        call_sid    = form.get("CallSid")
        
        # Check for DTMF digits first (key press), then speech
        digits      = form.get("Digits", "").strip()
        speech_text = form.get("SpeechResult", "").strip()
        from_phone  = form.get("From") or form.get("To", "")
        
        # If DTMF digits were pressed, use them as input
        if digits:
            speech_text = digits
            print(f"[DTMF] Caller pressed: {digits}")

        if not speech_text:
            twiml = build_response_twiml("I'm sorry, I didn't quite catch that. Could you please repeat?")
            return Response(content=twiml, media_type="application/xml")

        call_state = active_calls.get(call_sid, {
            "phone": from_phone, "history": [], "start_time": datetime.utcnow(),
            "transcript": "", "meeting_requested": False,
        })

        call_state["transcript"] += f"\nLEAD: {speech_text}"
        duration = (datetime.utcnow() - call_state["start_time"]).seconds
        call_state["history"].append({"role": "user", "content": speech_text})

        try:
            # Run blocking LLM call off the event loop with a hard 8-second timeout.
            # Twilio's webhook window is ~10s, so 8s gives us a safe buffer.
            result = await asyncio.wait_for(
                asyncio.to_thread(
                    route_healthcare_response,
                    speech_text,
                    call_state["history"],
                    call_state["phone"],
                    duration,
                ),
                timeout=8.0,
            )
        except asyncio.TimeoutError:
            print("⚠️ LLM timed out — returning instant fallback to Twilio")
            result = {
                "response": "I'm looking into that for you. Could you please hold on for just a moment and repeat your symptoms?",
                "action": "routine_guidance",
            }
        except Exception as e:
            print(f"❌ route_healthcare_response failed: {e}")
            result = {
                "response": "I'm experiencing a technical issue. Our specialist will call you back shortly.",
                "action": "routine_guidance"
            }

        ai_text = result["response"]
        action  = result["action"]

        call_state["transcript"] += f"\nAGENT: {ai_text}"
        call_state["history"].append({"role": "assistant", "content": ai_text})

        # Track appointment requests and scores from the response
        if action == "book_appointment" or result.get("appointment_requested"):
            call_state["meeting_requested"] = True
        if result.get("score"):
            call_state["score"] = result.get("score")

        active_calls[call_sid] = call_state

        if action == "emergency_escalation":
            try:
                transfer_call_to_human(call_sid)
            except Exception as e:
                print(f"⚠️ Failed to transfer call: {e}")
            twiml = build_response_twiml(ai_text, end_call=False)
        elif action == "end_call":
            twiml = build_response_twiml(ai_text, end_call=True)
        else:
            twiml = build_response_twiml(ai_text)

        return Response(content=twiml, media_type="application/xml")
    except Exception as e:
        print(f"❌ Error in voice_process: {e}")
        # Return a basic TwiML response to prevent Twilio error
        twiml = build_response_twiml("I'm sorry, we're experiencing a technical issue. Our team will call you back shortly.")
        return Response(content=twiml, media_type="application/xml")


@app.post("/voice/status")
async def voice_status(request: Request):
    form       = await request.form()
    call_sid   = form.get("CallSid")
    status     = form.get("CallStatus")
    duration   = int(form.get("CallDuration", 0))

    if status == "completed" and call_sid in active_calls:
        call_state = active_calls.pop(call_sid)
        transcript = call_state.get("transcript", "")
        phone      = call_state.get("phone", "")
        meeting_requested = call_state.get("meeting_requested", False)
        score      = call_state.get("score", None)

        update_call_log(call_sid, {
            "status":           "completed",
            "duration_seconds": duration,
            "transcript":       transcript,
            "ended_at":         datetime.utcnow(),
        })

        # Update lead score immediately if we have one from the call
        if score is not None:
            try:
                update_lead(phone, {"score": score})
            except Exception as e:
                print(f"⚠️ Failed to update lead score: {e}")

        # Get lead email for appointment booking
        lead_email = None
        try:
            lead_history = get_lead_history(phone)
            lead_email = lead_history.get("lead", {}).get("email")
        except Exception as e:
            print(f"⚠️ Failed to get lead email: {e}")

        asyncio.create_task(
            asyncio.to_thread(
                process_call_with_crew,
                transcript=transcript,
                call_sid=call_sid,
                lead_phone=phone,
                call_duration=duration,
                meeting_requested=meeting_requested,
                lead_email=lead_email,
                pre_call_score=score,
            )
        )

    return Response(
        content="<?xml version=\"1.0\" encoding=\"UTF-8\"?><Response/>",
        media_type="application/xml"
    )


# ════════════════════════════════════════════════════════
#  API ROUTES
# ════════════════════════════════════════════════════════

@app.get("/api/dashboard")
async def api_dashboard():
    return get_dashboard_stats()


@app.post("/api/chat")
async def api_chat(request: Request):
    body = await request.json()
    message = (body.get("message") or "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message required")

    raw_history = body.get("history", [])
    conversation_history = []
    if isinstance(raw_history, list):
        for item in raw_history:
            if isinstance(item, dict) and "content" in item:
                conversation_history.append({"role": item.get("role", "user"), "content": item.get("content", "")})
            elif isinstance(item, str):
                conversation_history.append({"role": "user", "content": item})
    lead_phone = body.get("lead_phone", "")

    result = await asyncio.to_thread(
        route_healthcare_response,
        message,
        conversation_history,
        lead_phone,
        0,
    )
    return {
        "response": result.get("response", ""),
        "action": result.get("action"),
        "confidence": result.get("confidence", 0.0),
    }


@app.get("/api/leads")
async def api_leads(status: str = None, limit: int = 100):
    return get_all_leads(status=status, limit=limit)


@app.get("/api/leads/{phone}")
async def api_lead_detail(phone: str):
    return get_lead_history(phone)


@app.post("/api/calls/outbound")
async def api_outbound_call(request: Request):
    body  = await request.json()
    phone = body.get("phone")
    name  = body.get("name", "")
    if not phone:
        raise HTTPException(status_code=400, detail="Phone number required")
    result = make_outbound_call(phone, name)
    if "error" in result:
        return JSONResponse(result, status_code=500)
    return result


@app.post("/api/leads/upload-spreadsheet")
async def api_upload_spreadsheet(file: UploadFile = File(...)):
    os.makedirs("./data/uploads", exist_ok=True)
    path = f"./data/uploads/{file.filename}"
    with open(path, "wb") as f:
        content = await file.read()
        f.write(content)
    return import_leads_from_spreadsheet(path)


@app.get("/api/leads/template/download")
async def api_download_template():
    path = create_leads_template()
    with open(path, "rb") as f:
        content = f.read()
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=leads_template.xlsx"},
    )


@app.post("/api/leads/{phone}/followup")
async def api_schedule_followup(phone: str, request: Request):
    body = await request.json()
    scheduled_at_str = body.get("scheduled_at", "")
    # Handle 'Z' suffix for UTC timezone (JavaScript Date.toISOString() format)
    if scheduled_at_str.endswith('Z'):
        scheduled_at_str = scheduled_at_str[:-1] + '+00:00'
    scheduled_at = datetime.fromisoformat(scheduled_at_str)
    notes = body.get("notes", "")
    name = body.get("name", "")
    result = schedule_followup(phone, name, scheduled_at, notes)
    send_followup_reminder_to_yourself(name, phone, notes)
    return result


@app.delete("/api/leads/{phone}/followup")
async def api_cancel_followup(phone: str):
    """Cancel all pending follow-ups for a lead."""
    result = cancel_followup(phone)
    return result


@app.delete("/api/leads/{phone}/meeting")
async def api_cancel_meeting(phone: str):
    """Cancel a scheduled meeting for a lead."""
    result = cancel_meeting(phone)
    
    # Also try to cancel Google Calendar events
    calendar_cancelled = False
    try:
        from tools.calendar_tools import get_lead_calendar_events, cancel_google_calendar_event
        events = get_lead_calendar_events(phone)
        for event in events:
            if cancel_google_calendar_event(event['event_id']):
                calendar_cancelled = True
    except Exception as e:
        print(f"⚠️ Failed to cancel calendar events: {e}")
    
    return {
        **result,
        "calendar_cancelled": calendar_cancelled
    }


@app.get("/data/about_me.txt")
async def get_about_me():
    if os.path.exists("data/about_me.txt"):
        return FileResponse("data/about_me.txt")
    return Response(status_code=404)


@app.post("/api/training/about-me")
async def save_about_me(request: Request):
    body = await request.json()
    content = body.get("content", "")
    os.makedirs("data", exist_ok=True)
    with open("data/about_me.txt", "w", encoding="utf-8") as f:
        f.write(content)
    return {"status": "success"}


@app.post("/api/training/upload")
async def upload_training_file(file: UploadFile = File(...), type: str = Form(...)):
    os.makedirs("data", exist_ok=True)
    file_location = f"data/{file.filename}"
    with open(file_location, "wb") as f:
        f.write(await file.read())
    return {"status": "success", "filename": file.filename}


@app.post("/api/knowledge/refresh")
async def api_refresh_knowledge():
    from tools.rag_tools import refresh_knowledge_base
    refresh_knowledge_base()
    return {"status": "Knowledge base refreshed successfully"}


@app.get("/api/active-calls")
async def api_active_calls():
    return {
        "count": len(active_calls),
        "calls": [
            {
                "call_sid": sid,
                "phone":    state["phone"],
                "duration": (datetime.utcnow() - state["start_time"]).seconds,
            }
            for sid, state in active_calls.items()
        ]
    }


@app.get("/api/dataset/diseases")
async def api_get_diseases():
    import csv
    if not os.path.exists("./data/medical_master_dataset.csv"):
        return {"diseases": []}
    diseases = []
    with open("./data/medical_master_dataset.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            diseases.append({
                "disease": row.get("Disease", ""),
                "symptoms": row.get("Symptoms", ""),
                "description": row.get("Description", "")
            })
    return {"diseases": diseases}


@app.get("/api/followups")
async def api_get_followups():
    """Get all pending follow-ups."""
    return get_pending_followups()


@app.get("/api/dataset/download")
async def api_download_dataset():
    if os.path.exists("./data/medical_master_dataset.csv"):
        return FileResponse(
            "./data/medical_master_dataset.csv",
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=medical_master_dataset.csv"}
        )
    return Response(status_code=404)


@app.post("/api/dataset/disease")
async def api_add_disease(request: Request):
    import csv
    body = await request.json()
    d = body.get("disease")
    description = body.get("description", "")
    symptoms = body.get("symptoms", [])
    precautions = body.get("precautions", ["", "", "", ""])
    while len(precautions) < 4:
        precautions.append("")
    medications = body.get("medications", [])
    diets = body.get("diets", [])
    workouts = body.get("workouts", [])
    
    def update_csv(filename, row):
        if os.path.exists(filename):
            with open(filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(row)
                
    update_csv('description.csv', [d, description])
    update_csv('precautions.csv', [d, precautions[0], precautions[1], precautions[2], precautions[3]])
    update_csv('medications.csv', [d, json.dumps(medications)])
    update_csv('diets.csv', [d, json.dumps(diets)])
    update_csv('workout.csv', [d, json.dumps(workouts)])
    
    if os.path.exists('Diseases_and_Symptoms_dataset.csv'):
        with open('Diseases_and_Symptoms_dataset.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader)
        new_row = [0] * len(header)
        new_row[0] = d
        symptoms_low = [s.lower() for s in symptoms]
        for j, col in enumerate(header):
            if col.lower() in symptoms_low:
                new_row[j] = 1
        update_csv('Diseases_and_Symptoms_dataset.csv', new_row)
        
    # Rebuild dataset
    from tools.medical_dataset_tools import build_master_dataset, query_master_dataset
    build_master_dataset()
    query_master_dataset("warmup") # refresh cache
    
    return {"status": "success"}

# ════════════════════════════════════════════════════════
#  DASHBOARD
# ════════════════════════════════════════════════════════

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    with open("./dashboard/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.get("/")
async def root():
    return {"message": "Medical Voice Triage Assistant is running!", "dashboard": "/dashboard"}


# ════════════════════════════════════════════════════════
#  RUN
# ════════════════════════════════════════════════════════

if __name__ == "__main__":
    uvicorn.run("main:app", host=APP_HOST, port=APP_PORT, reload=False, workers=1)