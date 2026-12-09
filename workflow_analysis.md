# Medical Voice Triage Assistant - Workflow and Deep Analysis

## 1. High-Level System Workflow

The project is an AI-powered voice triage assistant integrated with Twilio telephony. It handles real-time patient calls, analyzes symptoms against a robust medical dataset, and performs post-call administrative tasks. 

### The Lifecycle of a Patient Call
1. **Call Initiation**: 
   - A patient calls the Twilio number.
   - Twilio sends a webhook request to the FastAPI application at the `/voice/inbound` endpoint (`main.py`).
   - The system looks up the patient's phone number in the CRM (`tools/crm_tools.py`), greets them appropriately (new vs. returning patient), and starts an in-memory session.

2. **Real-Time Voice Processing loop**:
   - Twilio captures the patient's speech and sends the transcribed text to the `/voice/process` endpoint.
   - **Intent Classification**: The system quickly checks if the patient has an emergency (escalating to a human immediately), wants an appointment, or is saying goodbye.
   - **Symptom Matching**: The system takes the user's transcript and queries the medical dataset (`tools/medical_dataset_tools.py`). It uses a hybrid search mechanism (semantic embeddings + BM25 keyword matching) to find the closest matching condition.
   - **AI Generation**: If a high-confidence match is found, a structured response is returned. If the match is weak or requires reasoning, the system invokes the Groq LLM (`get_llm_fallback_response`) with a highly constrained prompt to generate a safe, non-hallucinated response based *only* on the retrieved medical data.
   - The text response is converted back to voice by Twilio and played to the patient.

3. **Call Termination & Post-Call Processing**:
   - Once the call ends, Twilio hits the `/voice/status` endpoint.
   - The call duration and full transcript are logged into the local database (`database/db.py`).
   - An asynchronous background task (`process_call_with_crew` in `crew/healthcare_crew.py`) is triggered. This utilizes CrewAI to have an agent read the entire transcript, summarize the patient's health concerns, determine required follow-up actions (like sending a WhatsApp confirmation or booking a calendar slot), and update the CRM without blocking the web server.

---

## 2. Deep File-by-File Analysis

### The Core Server
* **`main.py`**
  * **Why it's used**: This is the central nervous system of the application. It hosts the FastAPI server.
  * **Deep Analysis**: It binds Twilio's incoming webhooks to Python logic. It implements safety guardrails (like the `classify_intent` and `get_structured_ml_response` functions) to ensure emergencies bypass the LLM and are handled deterministically. It maintains an `active_calls` dictionary in memory to track state, conversation history, and call duration across the stateless Twilio HTTP requests.

### AI and Agents
* **`crew/healthcare_crew.py`**
  * **Why it's used**: Handles the heavy lifting after the call hangs up.
  * **Deep Analysis**: Employs Langchain/CrewAI to define a `Medical Administrative Agent`. Since LLM calls can take 10-30 seconds (which would cause Twilio to timeout if done mid-call), this crew runs asynchronously. It extracts structured data (symptoms, patient name, sentiment) from the raw transcript and orchestrates the CRM update and follow-up messaging.

### Data & Knowledge Retrieval
* **`tools/medical_dataset_tools.py`**
  * **Why it's used**: The source of truth for all medical advice given by the agent.
  * **Deep Analysis**: This script merges disparate CSV files (`description.csv`, `diets.csv`, `medications.csv`, `precautions.csv`, etc.) into a single `medical_master_dataset.csv`. During live calls, it uses a Hybrid Search strategy—combining `SentenceTransformers` (for semantic meaning, e.g., "head hurts" -> "headache") and `BM25` (for exact keyword overlap). This is the most critical component for preventing AI hallucinations, forcing the LLM to only speak from this vetted dataset.
* **`tools/rag_tools.py`**
  * **Why it's used**: Connects to the ChromaDB vector database.
  * **Deep Analysis**: While the system relies heavily on the structured CSV hybrid search, this file manages unstructured knowledge base queries using standard RAG (Retrieval-Augmented Generation) patterns.

### System Tools & Integrations
* **`tools/call_tools.py`**
  * **Why it's used**: Abstraction layer for Twilio's XML markup language (TwiML).
  * **Deep Analysis**: Functions like `build_response_twiml` generate the exact XML required by Twilio to perform `<Gather>` (listen for speech), `<Say>` (speak to the user), or `<Dial>` (transfer to a human agent).
* **`tools/crm_tools.py`**
  * **Why it's used**: Interacts with the backend database.
  * **Deep Analysis**: Provides clean, reusable functions to fetch lead history, log calls, and update patient statuses, isolating the SQL logic away from the API layer.
* **`tools/calendar_tools.py`, `email_tools.py`, `whatsapp_tools.py`**
  * **Why they are used**: Omnichannel follow-up mechanisms.
  * **Deep Analysis**: Executed primarily by the CrewAI agent post-call to send appointment invites, email summaries to human doctors, or SMS/WhatsApp reminders to the patient.
* **`tools/spreadsheet_tools.py`**
  * **Why it's used**: Bulk patient management.
  * **Deep Analysis**: Allows clinic administrators to upload an Excel file of patients via the dashboard, instantly populating the SQLite database to schedule bulk outbound callback campaigns.

### Database Architecture
* **`database/db.py` & `database/models.py`**
  * **Why it's used**: ORM layer utilizing SQLAlchemy.
  * **Deep Analysis**: Defines the schema. Key tables include `Leads` (patients) and `CallLogs`. By using SQLite locally, the system maintains a highly portable footprint while structuring patient telemetry over time.

### User Interface
* **`dashboard/index.html` & `dashboard/message.py`**
  * **Why it's used**: The web portal for medical staff.
  * **Deep Analysis**: An interactive frontend that consumes the `/api/` routes from `main.py`. It provides visualizations of call volumes, patient statuses, and allows administrators to trigger outbound calls or manage the medical dataset without touching the terminal.

### Voice Systems
* **`voice/stt.py` & `voice/tts.py`**
  * **Why it's used**: Pluggable Speech-to-Text and Text-to-Speech logic.
  * **Deep Analysis**: If the application requires migrating away from Twilio's native `<Gather>` transcription or native voices, these modules house logic for providers like Deepgram or ElevenLabs for higher fidelity audio processing.

### Configuration
* **`config/settings.py` & `.env`**
  * **Why it's used**: Environment management.
  * **Deep Analysis**: Centralizes variables like the Groq API Key, application ports, Twilio credentials, and system prompts (e.g., `HEALTH_CONFIDENCE_THRESHOLD`), ensuring the codebase is secure and portable across different environments.

---

## 3. Deep Analysis Summary

This architecture perfectly illustrates the modern **"Fast/Slow" Agentic pattern**:
1. **The Fast Path (`main.py` + `medical_dataset_tools.py`)**: Designed for sub-second latency required by real-time voice. It uses deterministic keyword routing and fast local embedding searches to respond instantly to the user without hallucinating.
2. **The Slow Path (`crew/healthcare_crew.py`)**: Runs outside the live call window. It takes its time using heavier LLMs to analyze, summarize, and execute multi-step integrations (CRM, Calendar, Email) without degrading the user's conversational experience.
