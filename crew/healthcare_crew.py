import json
from crewai import Agent, Task, Crew, Process
from langchain_groq import ChatGroq
from config.settings import GROQ_API_KEY, GROQ_MODEL
from tools.rag_tools import query_knowledge_base, load_knowledge_base
from tools.crm_tools import get_lead_history, update_lead, schedule_followup
from tools.calendar_tools import get_next_available_slot, book_google_meet
from tools.whatsapp_tools import send_followup_message, send_meeting_confirmation, send_callback_confirmation
from tools.email_tools import send_call_summary
import os

# Load medical knowledge/about me
_vectorstore = None

def get_vectorstore():
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = load_knowledge_base()
    return _vectorstore


def get_llm():
    """Get LLM for CrewAI agents using LangChain ChatGroq."""
    api_key_value = GROQ_API_KEY.get_secret_value() if GROQ_API_KEY is not None else None
    
    return ChatGroq(
        model=GROQ_MODEL,
        api_key=api_key_value,
        temperature=0.7,
    )


def load_about_me() -> str:
    """Load healthcare facility/service data."""
    path = "./data/about_me.txt"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return "Medical Triage Assistant system. Defaulting to general healthcare guidance."


ABOUT_ME = load_about_me()


# ════════════════════════════════════════════════════════
#  AGENT 1: HEALTHCARE TRIAGE AGENT
# ════════════════════════════════════════════════════════
def create_triage_agent() -> Agent:
    return Agent(
        role="Healthcare Triage Assistant",
        goal=(
            "Conduct professional, safe medical triage conversations over the phone. "
            "Identify user symptoms, check for emergency red flags, and provide grounded information "
            "from the medical knowledge base. Recommend professional consultation when necessary."
        ),
        backstory=f"""
You are a highly trained Healthcare Triage Assistant representing our medical service.
Here is information about the service you represent:

{ABOUT_ME}

Your personality:
- Calm, empathetic, and professional
- Safety-first approach
- Listens carefully to symptom descriptions
- Asks clarifying questions about duration and severity
- Never provides a definitive diagnosis
- Always includes a medical disclaimer

Your conversation flow:
1. Greet and introduce yourself as a triage assistant
2. Listen to symptom descriptions
3. Check for emergency signs (chest pain, breathing issues, etc.)
4. Ask about symptom duration and previous occurrences
5. Provide information based on medical knowledge
6. Suggest booking an appointment if symptoms persist
7. Warm close and disclaimer
""",
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
    )


# ════════════════════════════════════════════════════════
#  AGENT 2: MEDICAL DATA EXTRACTOR
# ════════════════════════════════════════════════════════
def create_extractor_agent() -> Agent:
    return Agent(
        role="Medical Case Extractor",
        goal=(
            "Extract detailed medical and patient information from the triage call transcript. "
            "Identify symptoms, duration, allergies, chronic conditions, and current medications."
        ),
        backstory="""
You are an expert at extracting structured medical information from patient conversation transcripts.
You focus on: symptoms mentioned, onset time, severity, patient history, and any mentioned medications.
You output clean, structured JSON for healthcare records.
""",
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
    )


# ════════════════════════════════════════════════════════
#  AGENT 3: SEVERITY & RISK SCORER
# ════════════════════════════════════════════════════════
def create_scorer_agent() -> Agent:
    return Agent(
        role="Severity Scoring Specialist",
        goal=(
            "Assess the severity and risk level of the patient's case based on the transcript. "
            "Score severity from 1-10 and categorize risk (low, medium, high, critical)."
        ),
        backstory="""
You analyze medical triage transcripts to determine urgency.
Scoring criteria:
- Presence of red flags (breathing, chest pain, stroke signs) -> 9-10 (Critical)
- Severe persistent symptoms -> 7-8 (High)
- Moderate symptoms affecting daily life -> 4-6 (Medium)
- Mild or common symptoms -> 1-3 (Low)

You also identify if an immediate emergency escalation was required.
Output structured JSON with score, risk_level, and reasoning.
""",
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
    )


# ════════════════════════════════════════════════════════
#  AGENT 4: MEDICAL CASE SUMMARIZER
# ════════════════════════════════════════════════════════
def create_summarizer_agent() -> Agent:
    return Agent(
        role="Medical Case Summarizer",
        goal=(
            "Create clear, professional medical summaries for clinical review. "
            "Summarize symptoms, patient concerns, and triage outcome."
        ),
        backstory="""
You produce professional SBAR-style (Situation, Background, Assessment, Recommendation) summaries 
from triage call transcripts. Your summaries are used by doctors and nurses to quickly understand 
a patient's status.
""",
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
    )


# ════════════════════════════════════════════════════════
#  AGENT 5: HEALTHCARE CASE MANAGER
# ════════════════════════════════════════════════════════
def create_case_manager_agent() -> Agent:
    return Agent(
        role="Healthcare Case Manager",
        goal=(
            "Manage post-call follow-ups, appointment bookings, and health profile updates. "
            "Ensure the patient receives appropriate follow-up instructions."
        ),
        backstory="""
You manage all patient follow-up activities:
- Update the patient's healthcare profile in the database
- Schedule follow-up check-in calls
- Confirm appointments booked during the call
- Send triage summaries to the patient (if applicable)
- Ensure clinical staff are notified of high-risk cases
""",
        llm=get_llm(),
        verbose=True,
        allow_delegation=False,
    )


# ════════════════════════════════════════════════════════
#  MAIN FUNCTION: Process a healthcare call with full crew
# ════════════════════════════════════════════════════════
def process_call_with_crew(
    transcript: str,
    call_sid: str,
    lead_phone: str,
    call_duration: int,
    direction: str = "inbound",
    meeting_requested: bool = False,
    lead_email: str | None = None,
    pre_call_score: float = None,
) -> dict:
    """
    After a triage call ends, run the full crew to analyze the medical case.
    """

    history = get_lead_history(lead_phone)
    history_str = json.dumps(history, default=str, indent=2)

    # ── TASK 1: Extract Medical Info ──────────────────────
    extract_task = Task(
        description=f"""
Analyze this triage call transcript and extract structured medical information.

TRANSCRIPT:
{transcript}

PREVIOUS HISTORY:
{history_str}

Extract and return a JSON object with these fields:
{{
  "full_name": "",
  "symptoms": "",
  "onset": "",
  "severity_description": "",
  "allergies": "",
  "chronic_conditions": "",
  "current_medications": "",
  "patient_category": "",
  "notes": ""
}}
""",
        expected_output="JSON object with extracted patient medical information",
        agent=create_extractor_agent(),
    )

    # ── TASK 2: Score Severity ───────────────────────────
    score_task = Task(
        description=f"""
Assess the clinical severity and risk of this case based on the transcript.

TRANSCRIPT:
{transcript}

Return a JSON object:
{{
  "severity_score": 7.5,
  "risk_level": "high",
  "emergency_flag": true/false,
  "reasoning": "Brief clinical reasoning"
}}
""",
        expected_output="JSON object with severity score and risk level",
        agent=create_scorer_agent(),
    )

    # ── TASK 3: Summarize the Case ───────────────────────
    summarize_task = Task(
        description=f"""
Create a professional medical summary of this triage call.

TRANSCRIPT:
{transcript}

Return a JSON object:
{{
  "summary": "Professional medical summary",
  "key_observations": ["obs 1", "obs 2"],
  "patient_concerns": ["concern 1", "concern 2"],
  "triage_recommendation": "Recommendation given to patient",
  "sentiment": "anxious/calm/distressed"
}}
""",
        expected_output="JSON object with clinical call summary",
        agent=create_summarizer_agent(),
    )

    # ── RUN THE CREW ─────────────────────────────────────
    crew = Crew(
        agents=[create_extractor_agent(), create_scorer_agent(), create_summarizer_agent()],
        tasks=[extract_task, score_task, summarize_task],
        process=Process.sequential,
        verbose=True,
    )

    results = crew.kickoff()

    # ── PARSE RESULTS ────────────────────────────────────
    def safe_json(text):
        try:
            start = text.find("{")
            end   = text.rfind("}") + 1
            return json.loads(text[start:end])
        except:
            return {}

    extracted  = safe_json(str(extract_task.output))
    scored     = safe_json(str(score_task.output))
    summarized = safe_json(str(summarize_task.output))

    patient_name = extracted.get("full_name") or history.get("lead", {}).get("full_name", "")
    severity     = scored.get("severity_score", pre_call_score if pre_call_score else 0.0)
    risk_level   = scored.get("risk_level", "low")
    summary      = summarized.get("summary", "")
    observations = summarized.get("key_observations", [])
    recommendation = summarized.get("triage_recommendation", "")

    # If CrewAI scoring failed but we have a pre_call_score, use it
    if severity == 0.0 and pre_call_score and pre_call_score > 0:
        severity = pre_call_score
        print(f"[CREW] Using pre_call_score {pre_call_score} as severity (CrewAI scoring returned 0)")
    
    # Ensure severity is within valid range
    if severity < 0:
        severity = 0.0
    elif severity > 10:
        severity = 10.0

    # ── UPDATE HEALTHCARE PROFILE & CRM ──────────────────
    update_data = {
        "full_name": patient_name,
        "notes": summary,
        "score": severity, # Mapping severity to score field for dashboard compatibility
    }
    
    # Only update if we have a valid score
    if severity > 0:
        update_lead(lead_phone, update_data)
        print(f"[CREW] Updated lead {lead_phone} with score: {severity}")
    else:
        # Set a default score based on risk level if severity is 0
        default_scores = {"critical": 9.0, "high": 7.5, "medium": 5.0, "low": 3.0}
        default_score = default_scores.get(risk_level, 5.0)
        update_data["score"] = default_score
        update_lead(lead_phone, update_data)
        print(f"[CREW] Set default score {default_score} for lead {lead_phone}")
    
    # Update Healthcare Profile specifically (this could be a new tool function, 
    # but for now we use update_lead if fields match or call a separate DB update)
    # Since crm_tools handles HealthcareLeadProfile in update_call_log, 
    # we'll ensure we update common fields.

    # ── BOOK APPOINTMENT IF REQUESTED ────────────────────
    meet_link = None
    slot_label = None
    if meeting_requested and lead_email:
        slot = get_next_available_slot()
        if slot:
            meeting = book_google_meet(
                lead_name=patient_name,
                lead_email=lead_email,
                slot_start=slot["start"],
                slot_end=slot["end"],
            )
            meet_link  = meeting.get("meet_link")
            slot_label = slot.get("label")
            update_lead(lead_phone, {
                "meeting_scheduled": True,
                "meeting_link": meet_link,
                "meeting_datetime": slot["start"],
            })
            if meet_link:
                send_meeting_confirmation(patient_name, lead_phone, meet_link, slot_label or "")

    # ── SEND WHATSAPP FOLLOW-UP ──────────────────────────
    if risk_level != "low":
        send_followup_message(patient_name, lead_phone)

    # ── SEND EMAIL SUMMARY ───────────────────────────────
    duration_str = f"{call_duration // 60}m {call_duration % 60}s"
    send_call_summary(
        patient_name=patient_name,
        patient_phone=lead_phone,
        call_duration=duration_str,
        transcript=transcript,
        summary=summary,
        key_points=observations,
        action_items=[recommendation],
        score=severity,
        interest_level=risk_level, # Mapping risk to interest level for dashboard
        meeting_link=meet_link or "",
    )

    return {
        "patient_name": patient_name,
        "severity":     severity,
        "risk_level":   risk_level,
        "summary":      summary,
        "meet_link":    meet_link,
    }
