import smtplib
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from config.settings import GMAIL_ADDRESS, GMAIL_APP_PASSWORD, SUMMARY_RECIPIENT


def send_email(to: str, subject: str, html_body: str, max_retries: int = 3, retry_delay: int = 2) -> bool:
    """Send an HTML email via Gmail SMTP with retry logic."""
    last_error = None
    
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                print(f"🔄 Retry attempt {attempt + 1}/{max_retries}...")
                time.sleep(retry_delay)
            
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"]    = GMAIL_ADDRESS or ""
            msg["To"]      = to
            msg.attach(MIMEText(html_body, "html"))

            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
                server.login(GMAIL_ADDRESS or "", GMAIL_APP_PASSWORD or "")
                server.sendmail(GMAIL_ADDRESS or "", to, msg.as_string())

            print(f"✅ Email sent to {to}")
            return True
            
        except (smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError, 
                ConnectionError, OSError) as e:
            # Network-related errors - retry
            last_error = e
            print(f"⚠️ Network error on attempt {attempt + 1}: {e}")
            continue
            
        except smtplib.SMTPAuthenticationError as e:
            # Authentication error - don't retry, fail immediately
            print(f"❌ Authentication failed: {e}")
            print("   Please check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
            return False
            
        except Exception as e:
            last_error = e
            print(f"⚠️ Unexpected error on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                continue
            break
    
    print(f"❌ Email send failed after {max_retries} attempts: {last_error}")
    return False


def send_call_summary(
    patient_name: str,
    patient_phone: str,
    call_duration: str,
    transcript: str,
    summary: str,
    key_points: list,
    action_items: list,
    score: float,
    interest_level: str,
    meeting_link: str | None = None,
    next_followup: str | None = None,
) -> bool:
    """Send a beautiful post-call summary email."""

    score_color = "#27ae60" if score >= 7 else "#f39c12" if score >= 4 else "#e74c3c"
    interest_color = "#27ae60" if interest_level == "interested" else "#e74c3c" if interest_level == "not_interested" else "#f39c12"

    key_points_html = "".join(f"<li>{p}</li>" for p in key_points) if key_points else "<li>No key points extracted</li>"
    action_items_html = "".join(f"<li>{a}</li>" for a in action_items) if action_items else "<li>No action items</li>"

    meeting_section = ""
    if meeting_link:
        meeting_section = f"""
        <div style="background:#e8f5e9;padding:15px;border-radius:8px;margin:15px 0;">
            <strong>📅 Google Meet Booked:</strong><br>
            <a href="{meeting_link}" style="color:#1a73e8;">{meeting_link}</a>
        </div>
        """

    followup_section = ""
    if next_followup:
        followup_section = f"""
        <div style="background:#fff3e0;padding:15px;border-radius:8px;margin:15px 0;">
            <strong>🔔 Next Follow-up:</strong> {next_followup}
        </div>
        """

    html = f"""
    <html>
    <body style="font-family:Arial,sans-serif;max-width:700px;margin:auto;padding:20px;color:#333;">

        <div style="background:linear-gradient(135deg,#667eea,#764ba2);padding:30px;border-radius:12px;text-align:center;margin-bottom:25px;">
            <h1 style="color:white;margin:0;font-size:24px;">🩺 Triage Call Summary</h1>
            <p style="color:rgba(255,255,255,0.85);margin:8px 0 0;">{datetime.now().strftime('%d %B %Y, %I:%M %p')}</p>
        </div>

        <div style="display:flex;gap:15px;margin-bottom:20px;">
            <div style="background:#f8f9fa;padding:20px;border-radius:10px;flex:1;">
                <h3 style="margin:0 0 10px;color:#555;">👤 Patient Info</h3>
                <p style="margin:5px 0;"><strong>Name:</strong> {patient_name or 'Unknown'}</p>
                <p style="margin:5px 0;"><strong>Phone:</strong> {patient_phone}</p>
                <p style="margin:5px 0;"><strong>Duration:</strong> {call_duration}</p>
            </div>
            <div style="background:#f8f9fa;padding:20px;border-radius:10px;flex:1;text-align:center;">
                <h3 style="margin:0 0 10px;color:#555;">⚠️ Severity Score</h3>
                <div style="font-size:48px;font-weight:bold;color:{score_color};">{score:.1f}</div>
                <div style="font-size:13px;color:#888;">out of 10</div>
                <span style="background:{interest_color};color:white;padding:4px 12px;border-radius:20px;font-size:12px;margin-top:8px;display:inline-block;">
                    {interest_level.replace('_', ' ').upper()}
                </span>
            </div>
        </div>

        <div style="background:#f0f4ff;padding:20px;border-radius:10px;margin-bottom:20px;">
            <h3 style="margin:0 0 10px;color:#4a5568;">📋 Call Summary</h3>
            <p style="margin:0;line-height:1.6;">{summary}</p>
        </div>

        <div style="background:#f8f9fa;padding:20px;border-radius:10px;margin-bottom:20px;">
            <h3 style="margin:0 0 10px;color:#4a5568;">💡 Key Points</h3>
            <ul style="margin:0;padding-left:20px;line-height:1.8;">{key_points_html}</ul>
        </div>

        <div style="background:#fff8e1;padding:20px;border-radius:10px;margin-bottom:20px;">
            <h3 style="margin:0 0 10px;color:#4a5568;">✅ Action Items</h3>
            <ul style="margin:0;padding-left:20px;line-height:1.8;">{action_items_html}</ul>
        </div>

        {meeting_section}
        {followup_section}

        <div style="background:#f8f9fa;padding:20px;border-radius:10px;margin-bottom:20px;">
            <h3 style="margin:0 0 10px;color:#4a5568;">📝 Full Transcript</h3>
            <div style="font-size:13px;line-height:1.7;color:#555;max-height:300px;overflow-y:auto;background:white;padding:15px;border-radius:8px;border:1px solid #eee;">
                {transcript or 'Transcript not available'}
            </div>
        </div>

        <div style="text-align:center;padding:20px;color:#aaa;font-size:12px;">
            Generated by Medical Voice Triage Assistant • {datetime.now().strftime('%Y')}
        </div>
    </body>
    </html>
    """

    subject = f"🩺 Triage Summary: {patient_name or patient_phone} | Severity: {score:.1f}/10"
    if not SUMMARY_RECIPIENT:
        print("❌ SUMMARY_RECIPIENT not configured")
        return False
    return send_email(SUMMARY_RECIPIENT, subject, html)
