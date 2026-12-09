from twilio.rest import Client
from config.settings import (
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN,
    WHATSAPP_FROM, YOUR_WHATSAPP,
)


def get_twilio_client() -> Client:
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def send_whatsapp_to_lead(phone: str, message: str) -> bool:
    """
    Send a WhatsApp message to a patient.
    Phone should be in format: +91xxxxxxxxxx
    """
    try:
        client = get_twilio_client()
        to = f"whatsapp:{phone}" if not phone.startswith("whatsapp:") else phone
        msg = client.messages.create(
            from_=WHATSAPP_FROM,
            to=to,
            body=message,
        )
        print(f"✅ WhatsApp sent to {phone}: {msg.sid}")
        return True
    except Exception as e:
        print(f"❌ WhatsApp send failed: {e}")
        return False


def send_followup_message(patient_name: str, phone: str) -> bool:
    """Send a warm health follow-up message after a call."""
    message = (
        f"Hi {patient_name or 'there'} 👋\n\n"
        f"This is Sarah, your medical triage assistant. "
        f"Thank you for reaching out today. I hope the triage information was helpful.\n\n"
        f"If your symptoms persist or worsen, please don't hesitate to consult a doctor. "
        f"Take care! 😊"
    )
    return send_whatsapp_to_lead(phone, message)


def send_meeting_confirmation(patient_name: str, phone: str, meet_link: str, time_label: str) -> bool:
    """Send appointment confirmation with Google Meet link."""
    message = (
        f"Hi {patient_name or 'there'} 🩺\n\n"
        f"Your medical consultation is confirmed!\n\n"
        f"📅 *Time:* {time_label}\n"
        f"🔗 *Consultation Link:* {meet_link}\n\n"
        f"Please save this link and join on time. If you have any test reports, please keep them handy. See you soon! 🩺"
    )
    return send_whatsapp_to_lead(phone, message)


def send_callback_confirmation(patient_name: str, phone: str, callback_time: str) -> bool:
    """Send medical callback scheduled confirmation."""
    message = (
        f"Hi {patient_name or 'there'} 📞\n\n"
        f"Our care team will call you back at *{callback_time}* "
        f"to discuss your health inquiry in detail.\n\n"
        f"Take care! 🙏"
    )
    return send_whatsapp_to_lead(phone, message)


def send_reminder_to_yourself(message: str) -> bool:
    """Send a reminder WhatsApp message to yourself."""
    if not YOUR_WHATSAPP:
        print("❌ YOUR_WHATSAPP is not configured")
        return False
    try:
        client = get_twilio_client()
        msg = client.messages.create(
            from_=WHATSAPP_FROM,
            to=YOUR_WHATSAPP,
            body=message,
        )
        print(f"✅ Reminder sent to you: {msg.sid}")
        return True
    except Exception as e:
        print(f"❌ Reminder send failed: {e}")
        return False


def send_followup_reminder_to_yourself(patient_name: str, phone: str, notes: str = "") -> bool:
    """Remind yourself to follow up with a patient."""
    message = (
        f"🔔 *Patient Follow-up Reminder*\n\n"
        f"👤 Patient: *{patient_name}*\n"
        f"📱 Phone: {phone}\n"
        f"📝 Triage Notes: {notes or 'No notes'}\n\n"
        f"Time to check in on them! 🩺"
    )
    return send_reminder_to_yourself(message)
