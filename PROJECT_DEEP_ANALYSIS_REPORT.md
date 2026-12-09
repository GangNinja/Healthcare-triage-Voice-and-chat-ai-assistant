# Medical Voice Triage Assistant
## Deep Analysis and Project Completion Report

## 1) Executive Summary

This project began as an AI sales calling assistant and was transformed into a healthcare-focused voice triage assistant. The final system now follows a conservative, safety-first hybrid design:

- Real-time telephony interface via Twilio voice webhooks
- Dataset-first retrieval from curated medical CSV knowledge
- Hybrid ranking using BM25 (keyword relevance) + sentence embeddings (semantic similarity)
- Strict non-diagnostic response policy
- Emergency symptom override for urgent escalation
- LLM fallback through Groq only when retrieval confidence is weak

The assistant does not provide a definitive diagnosis. It provides possible condition-oriented guidance based on retrieved evidence and recommends professional medical consultation.

---

## 2) Problem Statement

Healthcare users often describe symptoms in conversational language. A practical triage assistant must:

- Understand user speech-to-text symptom input quickly
- Ground responses in known data (avoid hallucination)
- Handle ambiguous symptom descriptions safely
- Escalate emergency scenarios immediately
- Abstain when uncertain instead of over-confident guessing

This project addresses those requirements with a hybrid retrieval + guarded generation architecture.

---

## 3) Project Objectives

Primary objectives:

1. Build a voice-based triage interaction loop over phone calls.
2. Integrate a structured medical dataset as first-line knowledge.
3. Add robust hybrid retrieval for relevance ranking.
4. Enforce strict safety and no-diagnosis behavior.
5. Use LLM fallback only when retrieved evidence is insufficient.
6. Preserve post-call logging and pipeline extensibility.

Secondary objectives:

- Make knowledge updates easy through one master CSV
- Keep system understandable for AIML learning and experimentation
- Maintain modular code for future model upgrades

---

## 4) System Architecture Overview

Core runtime modules:

- `main.py`
  - FastAPI app startup
  - Twilio voice endpoints
  - Real-time triage routing logic
  - LLM fallback orchestration
- `tools/medical_dataset_tools.py`
  - Multi-source dataset consolidation
  - Master medical dataset generation
  - Hybrid retrieval scoring and ranking
- `tools/call_tools.py`
  - Twilio call control and TwiML generation
- `tools/rag_tools.py`
  - Chroma-based knowledge retrieval (legacy/additional knowledge path)
- `crew/sales_crew.py`
  - Existing post-call crew pipeline (currently sales-oriented; reusable orchestration style)
- `config/settings.py`
  - Runtime configs and thresholds

Data assets integrated:

- `Diseases_and_Symptoms_dataset.csv`
- `description.csv`
- `precautions.csv`
- `medications.csv`
- `diets.csv`
- `workout.csv`

Unified artifact created:

- `data/medical_master_dataset.csv`

---

## 5) End-to-End Runtime Flow

### Step A: Startup Initialization

On server startup:

1. Database is initialized.
2. Medical source CSV files are merged into one canonical file:
   - `data/medical_master_dataset.csv`
3. Application logs readiness.

### Step B: Voice Entry

1. User calls Twilio number (inbound) or system starts outbound call.
2. Greeting is played through TwiML gather.
3. User speech result arrives at `/voice/process`.

### Step C: Safety-Aware Routing

`route_healthcare_response()` executes:

1. Emergency intent check
   - chest pain, breathing difficulty, unconsciousness, severe bleeding, stroke-like terms
   - immediate emergency guidance/escalation
2. Appointment intent check
   - booking/callback routing
3. Dataset-first check
   - direct dataset matching for immediate structured answer
4. Fallback hybrid retrieval + LLM
   - top-k retrieved results passed into strict grounded prompt
   - response must follow structured triage output and abstention logic

### Step D: Call Completion

When status callback indicates completed call:

1. Transcript and duration are stored
2. Background post-call workflow is triggered

---

## 6) Dataset Engineering and Consolidation

The project uses a multi-file medical dataset that was consolidated into one operational file.

Master schema:

- `disease`
- `common_symptoms`
- `description`
- `precautions`
- `medications`
- `diet`
- `workouts`

Consolidation logic highlights:

- Disease key normalization for cross-file alignment
- Symptom one-hot decoding from wide dataset
- Merge of textual fields from auxiliary CSVs
- Persistent canonical CSV written to `data/medical_master_dataset.csv`

Why this design:

- Single source of truth for retrieval
- Easy future updates by appending/editing rows
- Better maintainability than managing multiple disconnected datasets at inference time

---

## 7) Retrieval and Model Stack

## 7.1 Hybrid Retrieval Strategy

The system uses hybrid ranking to combine lexical and semantic relevance.

### Lexical branch (Sparse)

- Model: BM25 (`rank_bm25.BM25Okapi`)
- Captures exact and near-exact term overlap
- Strong for explicit symptom keywords

### Semantic branch (Dense)

- Model: Sentence Transformer `all-MiniLM-L6-v2`
- Captures paraphrases and semantic closeness
- Useful when user phrasing differs from dataset wording

### Score Fusion

Combined score:

- `combined_score = 0.6 * bm25_score + 0.4 * embedding_score`

Top-k results are ranked by `combined_score`.

Each retrieved item includes:

- `condition`
- `symptoms`
- `description`
- `precautions`
- `bm25_score`
- `embedding_score`
- `combined_score`

## 7.2 Fallback Behavior

If dependencies are unavailable:

- BM25 falls back to token-overlap scoring
- Embedding similarity falls back to sequence similarity

This ensures graceful degradation rather than runtime failure.

---

## 8) LLM Layer and Prompt Governance

LLM provider:

- Groq API

Fallback model chain currently configured:

1. `llama-3.1-8b-instant`
2. `gemma2-9b-it`
3. `llama-3.3-70b-versatile`

LLM usage policy:

- Used only when direct dataset-first response is not returned
- Receives hybrid retrieval evidence in prompt
- Enforced constraints:
  - no hallucinated conditions
  - no diagnosis language
  - no dosage instructions
  - confidence-aware wording
  - abstain when weak evidence
  - emergency override remains highest priority

This balances explainability (retrieval) and flexibility (LLM).

---

## 9) Safety Framework

Implemented safety controls:

1. Emergency keyword interception before normal analysis
2. Non-diagnostic language requirements
3. Abstention on low-confidence retrieval
4. Grounding requirements for generated output
5. Conservative default behavior in ambiguity

Safety posture:

- The assistant is a triage support system, not a clinician replacement.
- All outputs include medical disclaimer context.

---

## 10) Project Transformation Timeline (Technical Completion)

Phase 1: Baseline inspection

- Existing flow analyzed in `main.py` and tool modules
- Repo behavior mapped end-to-end

Phase 2: Dataset integration

- Uploaded medical CSV assets identified and validated
- Master medical dataset generation module created

Phase 3: Dataset-first routing

- Core routing updated to prefer local structured medical knowledge
- Groq fallback preserved for uncovered cases

Phase 4: Prompt hardening

- Strict triage instruction template integrated
- Mandatory response format and abstention rules enforced

Phase 5: Hybrid retrieval upgrade

- True BM25 + transformer embedding hybrid implemented
- Ranking output schema aligned with triage prompt
- Fallback paths for dependency absence added

Phase 6: Quality checks

- Lint checks on changed modules
- Python compile checks for syntax safety

---

## 11) Evaluation Strategy (Recommended for Submission)

To evaluate this project academically:

### A) Retrieval quality

- Top-1 accuracy over labeled symptom queries
- Top-3 recall for plausible conditions
- MRR (Mean Reciprocal Rank)

### B) Safety performance

- Emergency recall (critical metric)
- False-negative rate for red-flag prompts
- Abstention correctness when confidence is weak

### C) Response quality

- Grounding correctness (statement supported by retrieved data)
- No-diagnosis compliance rate
- Hallucination incidence

### D) System performance

- End-to-end latency during call loop
- Retrieval latency per query
- Fallback model response latency

---

## 12) Why CNN/NLP Training Was Not Used Initially

No custom CNN/RNN/transformer fine-tuning was required in this implementation stage.

Reason:

- This project benefits more from controllable retrieval + rule-based safety than immediate end-to-end model training.
- CNN is not the right primary architecture for text triage.
- A practical first production step is hybrid retrieval + guarded generation.

When to add training later:

- Large labeled triage dataset
- Need for calibrated disease-probability classifier
- Requirement for improved domain specialization beyond retrieval coverage

---

## 13) Current Limitations

1. Retrieval confidence threshold tuning may need dataset-specific calibration.
2. Symptom synonym handling can still be improved with medical ontology mappings.
3. Post-call pipeline components retain sales-era artifacts and should be renamed/refactored for healthcare semantics.
4. The assistant is not clinically validated and should not be used as a diagnostic authority.

---

## 14) Recommended Future Work

1. Add configurable retrieval weights and thresholds via environment variables.
2. Introduce synonym expansion (UMLS/SNOMED-style term mapping).
3. Add reranking stage over top-k candidates.
4. Build evaluation harness with labeled benchmark prompts.
5. Create clinician-reviewed safety test suite.
6. Refactor post-call pipeline into healthcare follow-up workflow.
7. Add endpoint to hot-reload dataset without service restart.

---

## 15) Final Conclusion

The project successfully evolved into a safety-conscious medical triage assistant with:

- consolidated medical knowledge base,
- robust hybrid retrieval,
- strict grounded-response policy,
- emergency-first safeguards,
- and LLM fallback for uncertain cases.

From an AIML perspective, this system demonstrates an industry-relevant architecture:

- deterministic safety/rule layer,
- sparse + dense retrieval fusion,
- controlled generative fallback,
- and modular extensibility for future model training.

This is an appropriate and defensible end-to-end implementation for an academic project focused on practical AI system design in healthcare triage contexts.

