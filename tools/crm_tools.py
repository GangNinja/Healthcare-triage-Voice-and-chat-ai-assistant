import json
from datetime import datetime
from typing import Any, Dict, List, Optional, cast
from sqlalchemy import func
from database.models import Lead, CallLog, FollowUp, LeadStatus, HealthcareLeadProfile
from database.db import SessionLocal


def get_or_create_lead(phone: str, name: Optional[str] = None, source: str = "inbound") -> Dict[str, Any]:
    """Get existing lead or create a new one."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if not lead:
            lead = Lead(phone=phone, full_name=name, source=source)
            db.add(lead)
            db.commit() 
            db.refresh(lead)
        _ensure_healthcare_profile(db, phone, source=source)
        db.commit()
        return _lead_to_dict(lead)
    finally:
        db.close()


def update_lead(phone: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Update lead information after a call."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if not lead:
            lead = Lead(phone=phone)
            db.add(lead)

        for key, value in data.items():
            if hasattr(lead, key) and value is not None:
                setattr(lead, key, value)

        lead_any = cast(Any, lead)
        lead_any.updated_at = datetime.now()
        db.commit()
        db.refresh(lead)
        return _lead_to_dict(lead)
    finally:
        db.close()


def get_lead_history(phone: str) -> Dict[str, Any]:
    """Get all previous call history for a lead."""
    db = SessionLocal()
    try:
        lead  = db.query(Lead).filter(Lead.phone == phone).first()
        calls = db.query(CallLog).filter(CallLog.lead_phone == phone).all()

        profile = db.query(HealthcareLeadProfile).filter(HealthcareLeadProfile.lead_phone == phone).first()
        history: Dict[str, Any] = {
            "lead": _lead_to_dict(lead) if lead else {},
            "healthcare_profile": _healthcare_profile_to_dict(profile),
            "total_calls": len(calls),
            "call_history": [_call_to_dict(c) for c in calls[-5:]],  # last 5 calls
        }
        return history
    finally:
        db.close()


def save_call_log(data: Dict[str, Any]) -> Dict[str, Any]:
    """Save a new call log entry."""
    db = SessionLocal()
    try:
        # Only pass valid column keys to the model constructor
        valid_cols = {c.name for c in CallLog.__table__.columns}
        call = CallLog(**{k: v for k, v in data.items() if k in valid_cols})
        db.add(call)

        # Update lead's total_calls
        lead = db.query(Lead).filter(Lead.phone == data.get("lead_phone")).first()
        if lead:
              lead_any = cast(Any, lead)
              current_calls = lead_any.total_calls if lead_any.total_calls is not None else 0
              lead_any.total_calls = current_calls + 1
              lead_any.status = LeadStatus.CONTACTED
              lead_any.updated_at = datetime.now()

              call_direction = str(data.get("direction") or "").lower()
              source = str(data.get("direction") or lead_any.source or "inbound")
              profile = _ensure_healthcare_profile(db, lead_any.phone, source=source)
              profile.lead_type = _derive_lead_type(call_direction, profile.lead_type)
              profile.updated_at = datetime.now()

        db.commit()
        db.refresh(call)
        return _call_to_dict(call)
    finally:
        db.close()


def update_call_log(call_sid: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Update an existing call log."""
    db = SessionLocal()
    try:
        call = db.query(CallLog).filter(CallLog.call_sid == call_sid).first()
        if call:
            call_any = cast(Any, call)
            for key, value in data.items():
                if hasattr(call_any, key) and value is not None:
                    setattr(call_any, key, value)

            lead = db.query(Lead).filter(Lead.phone == call_any.lead_phone).first()
            if lead:
                profile = _ensure_healthcare_profile(db, lead.phone, source=lead.source or "inbound")
                transcript_text = str(data.get("transcript") or call_any.transcript or "").lower()
                
                # Update lead score if score_after_call is provided
                score_after_call = data.get("score_after_call")
                if score_after_call is not None and score_after_call > 0:
                    lead.score = score_after_call
                
                if _has_emergency_signal(transcript_text):
                    profile.emergency_flag = True
                    profile.risk_level = "critical"
                    profile.lead_type = "emergency_case"
                    profile.last_intent = "EMERGENCY"
                    profile.triage_status = "escalated"
                    # Set high score for emergencies
                    lead.score = max(lead.score, 9.0)
                elif call_any.meeting_booked or call_any.callback_scheduled:
                    profile.appointment_requested = True
                    profile.last_intent = "APPOINTMENT"
                    profile.lead_type = "appointment_case"
                    profile.triage_status = "under_review"
                    # Set good score for appointment requests
                    lead.score = max(lead.score, 7.0)
                else:
                    profile.last_intent = profile.last_intent or "SYMPTOM"
                    if profile.triage_status == "open":
                        profile.triage_status = "under_review"
                profile.updated_at = datetime.now()
                lead.updated_at = datetime.now()
            db.commit()
            db.refresh(call)
        return _call_to_dict(call) if call else {}
    finally:
        db.close()


def schedule_followup(phone: str, name: Optional[str], scheduled_at: datetime, notes: str = "") -> Dict[str, Any]:
    """Schedule a follow-up for a lead."""
    db = SessionLocal()
    try:
        followup = FollowUp(
            lead_phone=phone,
            lead_name=name,
            scheduled_at=scheduled_at,
            notes=notes,
        )
        db.add(followup)

        # Update lead's next followup date
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if lead:
              lead_any = cast(Any, lead)
              lead_any.next_followup_date = scheduled_at
              lead_any.status = LeadStatus.FOLLOW_UP
              lead_any.updated_at = datetime.now()

        db.commit()
        db.refresh(followup)
        return {"id": followup.id, "scheduled_at": str(followup.scheduled_at)}
    finally:
        db.close()


def cancel_followup(phone: str) -> Dict[str, Any]:
    """Cancel all pending follow-ups for a lead."""
    db = SessionLocal()
    try:
        # Find all pending follow-ups for this phone
        followups = db.query(FollowUp).filter(
            FollowUp.lead_phone == phone,
            FollowUp.completed == False
        ).all()
        
        cancelled_count = 0
        for followup in followups:
            followup.completed = True
            cancelled_count += 1
        
        # Update lead status
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if lead:
            lead_any = cast(Any, lead)
            lead_any.next_followup_date = None
            if lead_any.status == LeadStatus.FOLLOW_UP:
                lead_any.status = LeadStatus.CONTACTED
            lead_any.updated_at = datetime.now()
        
        db.commit()
        return {
            "cancelled": cancelled_count > 0,
            "count": cancelled_count,
            "message": f"Cancelled {cancelled_count} follow-up(s)" if cancelled_count > 0 else "No pending follow-ups found"
        }
    finally:
        db.close()


def cancel_meeting(phone: str) -> Dict[str, Any]:
    """Cancel a scheduled meeting for a lead (updates database, Google Calendar handled separately)."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if lead:
            lead_any = cast(Any, lead)
            was_scheduled = lead_any.meeting_scheduled
            lead_any.meeting_scheduled = False
            lead_any.meeting_link = None
            lead_any.meeting_datetime = None
            lead_any.updated_at = datetime.now()
            
            db.commit()
            return {
                "cancelled": was_scheduled,
                "message": "Meeting cancelled" if was_scheduled else "No meeting was scheduled"
            }
        return {"cancelled": False, "message": "Lead not found"}
    finally:
        db.close()


def get_pending_followups(limit: int = 50) -> List[Dict[str, Any]]:
    """Get all pending (uncompleted) follow-ups ordered by scheduled time."""
    db = SessionLocal()
    try:
        followups = db.query(FollowUp).filter(
            FollowUp.completed == False
        ).order_by(FollowUp.scheduled_at.asc()).limit(limit).all()
        
        result = []
        for fu in followups:
            fu_dict = _followup_to_dict(fu)
            # Include lead info if available
            lead = db.query(Lead).filter(Lead.phone == fu.lead_phone).first()
            if lead:
                fu_dict["lead"] = _lead_to_dict(lead)
            result.append(fu_dict)
        
        return result
    finally:
        db.close()


def _followup_to_dict(followup: Optional[FollowUp]) -> Dict[str, Any]:
    if not followup:
        return {}
    return {c.name: getattr(followup, c.name) for c in followup.__table__.columns}


def get_all_leads(status: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
    """Get all leads, optionally filtered by status."""
    db = SessionLocal()
    try:
        query = db.query(Lead)
        if status:
            query = query.filter(Lead.status == status)
        leads = query.order_by(Lead.updated_at.desc()).limit(limit).all()
        return [_lead_to_dict(l) for l in leads]
    finally:
        db.close()


def get_dashboard_stats() -> Dict[str, Any]:
    """Get stats for the dashboard."""
    db = SessionLocal()
    try:
        total_leads     = db.query(Lead).count()
        interested      = db.query(Lead).filter(Lead.interest_level == "interested").count()
        not_interested  = db.query(Lead).filter(Lead.interest_level == "not_interested").count()
        meetings        = db.query(Lead).filter(Lead.meeting_scheduled == True).count()
        converted       = db.query(Lead).filter(Lead.status == LeadStatus.CONVERTED).count()
        total_calls     = db.query(CallLog).count()
        pending_followups = db.query(FollowUp).filter(FollowUp.completed == False).count()

        # Recent calls
        recent_calls = db.query(CallLog).order_by(CallLog.created_at.desc()).limit(10).all()

        # Top leads by score
        top_leads = db.query(Lead).order_by(Lead.score.desc()).limit(5).all()
        emergency_cases = db.query(HealthcareLeadProfile).filter(HealthcareLeadProfile.emergency_flag == True).count()
        appointment_cases = db.query(HealthcareLeadProfile).filter(HealthcareLeadProfile.appointment_requested == True).count()
        inbound_patients = db.query(HealthcareLeadProfile).filter(HealthcareLeadProfile.lead_type == "inbound_patient").count()
        outbound_followups = db.query(HealthcareLeadProfile).filter(HealthcareLeadProfile.lead_type == "outbound_followup").count()

        return {
            "total_leads":       total_leads,
            "interested":        interested,
            "not_interested":    not_interested,
            "meetings_booked":   meetings,
            "converted":         converted,
            "total_calls":       total_calls,
            "pending_followups": pending_followups,
            "conversion_rate":   round((converted / total_leads * 100) if total_leads > 0 else 0, 1),
            "recent_calls":      [_call_to_dict(c) for c in recent_calls],
            "top_leads":         [_lead_to_dict(l) for l in top_leads],
            "healthcare_metrics": {
                "emergency_cases": emergency_cases,
                "appointment_cases": appointment_cases,
                "inbound_patients": inbound_patients,
                "outbound_followups": outbound_followups,
            },
        }
    finally:
        db.close()


# ── Private helpers ──────────────────────────────────────

def _lead_to_dict(lead: Optional[Lead]) -> Dict[str, Any]:
    if not lead:
        return {}
    return {c.name: getattr(lead, c.name) for c in lead.__table__.columns}


def _call_to_dict(call: Optional[CallLog]) -> Dict[str, Any]:
    if not call:
        return {}
    return {c.name: getattr(call, c.name) for c in call.__table__.columns}


def _healthcare_profile_to_dict(profile: Optional[HealthcareLeadProfile]) -> Dict[str, Any]:
    if not profile:
        return {}
    return {c.name: getattr(profile, c.name) for c in profile.__table__.columns}


def _ensure_healthcare_profile(db, phone: str, source: str = "inbound") -> HealthcareLeadProfile:
    profile = db.query(HealthcareLeadProfile).filter(HealthcareLeadProfile.lead_phone == phone).first()
    if profile:
        return profile
    call_source = str(source or "inbound").lower()
    lead_type = "outbound_followup" if call_source == "outbound" else "inbound_patient"
    profile = HealthcareLeadProfile(
        lead_phone=phone,
        lead_type=lead_type,
        triage_status="open",
        risk_level="low",
    )
    db.add(profile)
    db.flush()
    return profile


def _derive_lead_type(call_direction: str, current_lead_type: str) -> str:
    if call_direction == "inbound":
        return "inbound_patient"
    if call_direction == "outbound":
        return "outbound_followup"
    return current_lead_type or "general_inquiry"


def _has_emergency_signal(text: str) -> bool:
    emergency_terms = [
        "chest pain",
        "cannot breathe",
        "can't breathe",
        "shortness of breath",
        "unconscious",
        "passed out",
        "heavy bleeding",
        "stroke",
        "seizure",
        "heart attack",
    ]
    lowered = text.lower()
    return any(term in lowered for term in emergency_terms)
