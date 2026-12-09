from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()


class CallDirection(str, enum.Enum):
    INBOUND  = "inbound"
    OUTBOUND = "outbound"


class CallStatus(str, enum.Enum):
    SCHEDULED  = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED  = "completed"
    MISSED     = "missed"
    TRANSFERRED = "transferred"
    CALLBACK_SCHEDULED = "callback_scheduled"


class LeadStatus(str, enum.Enum):
    NEW         = "new"
    CONTACTED   = "contacted"
    INTERESTED  = "interested"
    NOT_INTERESTED = "not_interested"
    MEETING_SCHEDULED = "meeting_scheduled"
    FOLLOW_UP   = "follow_up"
    CONVERTED   = "converted"
    LOST        = "lost"


class Lead(Base):
    __tablename__ = "leads"

    id                  = Column(Integer, primary_key=True, index=True)

    # ── Personal Info ──────────────────────
    full_name           = Column(String, nullable=True)
    phone               = Column(String, unique=True, index=True)
    email               = Column(String, nullable=True)
    company             = Column(String, nullable=True)
    designation         = Column(String, nullable=True)
    location            = Column(String, nullable=True)
    whatsapp_number     = Column(String, nullable=True)

    # ── Business Info ──────────────────────
    industry            = Column(String, nullable=True)
    company_size        = Column(String, nullable=True)
    pain_points         = Column(Text, nullable=True)
    current_solution    = Column(String, nullable=True)
    budget              = Column(String, nullable=True)
    timeline            = Column(String, nullable=True)
    is_decision_maker   = Column(Boolean, default=False)
    requirements        = Column(Text, nullable=True)

    # ── Lead Status & Scoring ──────────────
    status              = Column(Enum(LeadStatus), default=LeadStatus.NEW)
    interest_level      = Column(String, nullable=True)   # interested / not_interested / neutral
    score               = Column(Float, default=0.0)      # 0.0 - 10.0
    score_breakdown     = Column(Text, nullable=True)     # JSON string of score details
    conversion_probability = Column(Float, default=0.0)  # percentage

    # ── Meeting ────────────────────────────
    meeting_scheduled   = Column(Boolean, default=False)
    meeting_link        = Column(String, nullable=True)
    meeting_datetime    = Column(DateTime, nullable=True)

    # ── Follow-up ──────────────────────────
    next_followup_date  = Column(DateTime, nullable=True)
    followup_notes      = Column(Text, nullable=True)
    total_calls         = Column(Integer, default=0)

    # ── Source ─────────────────────────────
    source              = Column(String, nullable=True)   # spreadsheet / inbound / manual
    notes               = Column(Text, nullable=True)

    # ── Timestamps ────────────────────────
    created_at          = Column(DateTime, default=func.now())
    updated_at          = Column(DateTime, default=func.now(), onupdate=func.now())


class CallLog(Base):
    __tablename__ = "call_logs"

    id                  = Column(Integer, primary_key=True, index=True)
    call_sid            = Column(String, unique=True, index=True)   # Twilio Call SID
    lead_phone          = Column(String, index=True)
    lead_name           = Column(String, nullable=True)
    direction           = Column(Enum(CallDirection))
    status              = Column(Enum(CallStatus), default=CallStatus.IN_PROGRESS)

    # ── Call Details ───────────────────────
    duration_seconds    = Column(Integer, default=0)
    recording_url       = Column(String, nullable=True)
    transcript          = Column(Text, nullable=True)

    # ── AI Analysis ────────────────────────
    summary             = Column(Text, nullable=True)
    key_points          = Column(Text, nullable=True)    # JSON
    objections_raised   = Column(Text, nullable=True)    # JSON
    action_items        = Column(Text, nullable=True)    # JSON
    sentiment           = Column(String, nullable=True)  # positive/neutral/negative
    score_after_call    = Column(Float, nullable=True)

    # ── Outcomes ───────────────────────────
    meeting_booked      = Column(Boolean, default=False)
    callback_scheduled  = Column(Boolean, default=False)
    callback_datetime   = Column(DateTime, nullable=True)
    transferred         = Column(Boolean, default=False)

    # ── Timestamps ────────────────────────
    started_at          = Column(DateTime, default=func.now())
    ended_at            = Column(DateTime, nullable=True)
    created_at          = Column(DateTime, default=func.now())


class FollowUp(Base):
    __tablename__ = "followups"

    id                  = Column(Integer, primary_key=True, index=True)
    lead_phone          = Column(String, index=True)
    lead_name           = Column(String, nullable=True)
    scheduled_at        = Column(DateTime)
    notes               = Column(Text, nullable=True)
    completed           = Column(Boolean, default=False)
    whatsapp_sent       = Column(Boolean, default=False)
    email_sent          = Column(Boolean, default=False)
    created_at          = Column(DateTime, default=func.now())


class HealthcareLeadProfile(Base):
    __tablename__ = "healthcare_lead_profiles"

    id                       = Column(Integer, primary_key=True, index=True)
    lead_phone               = Column(String, unique=True, index=True)
    lead_type                = Column(String, default="general_inquiry")  # inbound_patient/outbound_followup/emergency_case/etc.
    patient_category         = Column(String, nullable=True)              # adult/child/senior/pregnancy/etc.
    triage_status            = Column(String, default="open")             # open/under_review/escalated/closed
    last_intent              = Column(String, nullable=True)              # EMERGENCY/APPOINTMENT/SYMPTOM
    last_possible_condition  = Column(String, nullable=True)
    confidence_level         = Column(String, nullable=True)              # high/medium/low
    risk_level               = Column(String, default="low")              # low/medium/high/critical
    emergency_flag           = Column(Boolean, default=False)
    appointment_requested    = Column(Boolean, default=False)
    preferred_hospital       = Column(String, nullable=True)
    preferred_doctor         = Column(String, nullable=True)
    allergies                = Column(Text, nullable=True)
    chronic_conditions       = Column(Text, nullable=True)
    current_medications      = Column(Text, nullable=True)
    last_followup_outcome    = Column(Text, nullable=True)
    case_notes               = Column(Text, nullable=True)
    created_at               = Column(DateTime, default=func.now())
    updated_at               = Column(DateTime, default=func.now(), onupdate=func.now())
