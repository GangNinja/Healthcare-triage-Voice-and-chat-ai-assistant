import os
import json
from typing import Optional, List
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from config.settings import GOOGLE_CALENDAR_ID, MEETING_DURATION_MINUTES

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/calendar.events",
]
TOKEN_PATH = "./data/google_token.json"
CREDS_PATH = "./data/google_credentials.json"


def get_google_service():
    """Authenticate and return Google Calendar service."""
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def get_available_slots(days_ahead: int = 7) -> list:
    """
    Get available time slots in the next N days.
    Returns slots during working hours (9 AM - 6 PM).
    """
    service = get_google_service()
    now = datetime.utcnow()

    # Get busy times from calendar
    time_min = now.isoformat() + "Z"
    time_max = (now + timedelta(days=days_ahead)).isoformat() + "Z"

    freebusy = service.freebusy().query(body={
        "timeMin": time_min,
        "timeMax": time_max,
        "items": [{"id": GOOGLE_CALENDAR_ID}],
    }).execute()

    busy_times = freebusy["calendars"][GOOGLE_CALENDAR_ID]["busy"]

    # Generate 30-min slots during working hours
    available = []
    current = now.replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)

    for _ in range(days_ahead):
        slot_time = current
        while slot_time.hour < 18:
            slot_end = slot_time + timedelta(minutes=MEETING_DURATION_MINUTES)
            is_busy = any(
                datetime.fromisoformat(b["start"].replace("Z", "")) <= slot_time <
                datetime.fromisoformat(b["end"].replace("Z", ""))
                for b in busy_times
            )
            if not is_busy:
                available.append({
                    "start": slot_time.isoformat(),
                    "end": slot_end.isoformat(),
                    "label": slot_time.strftime("%A, %d %B at %I:%M %p"),
                })
            slot_time += timedelta(minutes=30)
        current += timedelta(days=1)

    return available[:10]  # Return next 10 available slots


def book_google_meet(
    lead_name: str,
    lead_email: str,
    slot_start: str,
    slot_end: str,
    agenda: str = "",
) -> dict:
    """
    Book a Google Meet meeting and return the meet link.
    """
    service = get_google_service()

    event = {
        "summary": f"Meeting with {lead_name}",
        "description": agenda or f"Sales discovery call with {lead_name}.",
        "start": {"dateTime": slot_start, "timeZone": "Asia/Kolkata"},
        "end":   {"dateTime": slot_end,   "timeZone": "Asia/Kolkata"},
        "attendees": [{"email": lead_email}] if lead_email else [],
        "conferenceData": {
            "createRequest": {
                "requestId": f"meet-{lead_name}-{slot_start}",
                "conferenceSolutionKey": {"type": "hangoutsMeet"},
            }
        },
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "email",  "minutes": 60},
                {"method": "popup",  "minutes": 15},
            ],
        },
    }

    created = service.events().insert(
        calendarId=GOOGLE_CALENDAR_ID,
        body=event,
        conferenceDataVersion=1,
        sendUpdates="all",
    ).execute()

    meet_link = created.get("hangoutLink", "")
    return {
        "event_id":   created["id"],
        "meet_link":  meet_link,
        "start":      slot_start,
        "end":        slot_end,
        "calendar_link": created.get("htmlLink", ""),
    }


def get_next_available_slot() -> Optional[dict]:
    """Get the very next available slot (used by AI during calls)."""
    slots = get_available_slots(days_ahead=5)
    return slots[0] if slots else None


def cancel_google_calendar_event(event_id: str) -> bool:
    """
    Cancel/delete a Google Calendar event by its ID.
    Returns True if successful, False otherwise.
    """
    try:
        service = get_google_service()
        service.events().delete(
            calendarId=GOOGLE_CALENDAR_ID,
            eventId=event_id,
            sendUpdates="all"  # Send cancellation emails to attendees
        ).execute()
        return True
    except Exception as e:
        print(f"⚠️ Failed to cancel calendar event {event_id}: {e}")
        return False


def get_lead_calendar_events(phone: str) -> List[dict]:
    """
    Get upcoming calendar events for a lead (by matching email or phone in event description).
    Returns list of events that can be cancelled.
    """
    try:
        service = get_google_service()
        now = datetime.utcnow()
        time_min = now.isoformat() + "Z"
        
        # Get upcoming events
        events_result = service.events().list(
            calendarId=GOOGLE_CALENDAR_ID,
            timeMin=time_min,
            maxResults=50,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        matching_events = []
        
        for event in events:
            # Check if event is related to this lead (by phone in description or attendees)
            description = event.get('description', '')
            attendees = event.get('attendees', [])
            
            # Check if phone number is in description or attendee emails
            if phone in description or any(phone in attendee.get('email', '') for attendee in attendees):
                matching_events.append({
                    'event_id': event['id'],
                    'summary': event.get('summary', ''),
                    'start': event['start'].get('dateTime', event['start'].get('date', '')),
                    'description': description
                })
        
        return matching_events
    except Exception as e:
        print(f"⚠️ Failed to get calendar events for {phone}: {e}")
        return []
