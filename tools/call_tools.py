from typing import Optional
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from twilio.twiml.voice_response import VoiceResponse, Gather, Say
from config.settings import (
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN,
    TWILIO_PHONE_NUMBER, YOUR_REAL_NUMBER, BASE_URL,
)


def get_twilio_client() -> Client:
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def make_outbound_call(to_phone: str, lead_name: str = "") -> dict:
    """
    Initiate an outbound call to a lead.
    NOTE: BASE_URL must be a public ngrok URL, NOT localhost.
    """
    client = get_twilio_client()
    safe_name = lead_name.replace(" ", "%20").replace("&", "and")

    try:
        call = client.calls.create(
            to=to_phone,
            from_=TWILIO_PHONE_NUMBER,
            url=f"{BASE_URL}/voice/outbound?lead_name={safe_name}",
            status_callback=f"{BASE_URL}/voice/status",
            status_callback_method="POST",
        )
        return {"call_sid": call.sid, "status": call.status}
    except TwilioRestException as e:
        print(f"❌ Twilio Error: {e}")
        if e.code == 20003:
            return {"error": "Twilio Authentication Failed. Check your Account SID and Auth Token."}
        if e.code == 21219:
            return {"error": f"Twilio Trial Account Error: The number {to_phone} is unverified."}
        return {"error": str(e)}
    except Exception as e:
        print(f"❌ Unexpected error in make_outbound_call: {e}")
        return {"error": "An unexpected error occurred while initiating the call."}


def transfer_call_to_human(call_sid: str) -> bool:
    """Transfer ongoing call to your real number."""
    client = get_twilio_client()
    response = VoiceResponse()
    response.say(
        "Please hold for a moment. I am connecting you with our team.",
        voice="Polly.Raveena",
    )
    response.dial(YOUR_REAL_NUMBER)
    client.calls(call_sid).update(twiml=str(response))
    return True


def end_call(call_sid: str) -> bool:
    """End an ongoing call."""
    client = get_twilio_client()
    client.calls(call_sid).update(status="completed")
    return True


def get_call_recording(call_sid: str) -> Optional[str]:
    """Get recording URL for a completed call."""
    client = get_twilio_client()
    recordings = client.recordings.list(call_sid=call_sid, limit=1)
    if recordings:
        uri = recordings[0].uri
        if not uri:
            return None
        base = uri.rsplit('.json', 1)[0]
        return f"https://api.twilio.com{base}.mp3"
    return None


def _make_gather(action_url: str, num_digits: int = None) -> Gather:
    """
    Standardised Gather verb used by every TwiML builder.

    timeout=15      Twilio waits 15 s for the caller to START speaking.
                    The default is only 5 s — if the caller pauses to think
                    after the AI finishes speaking the call would drop silently.
    speech_timeout  3 s of silence after the caller starts = end of utterance.
                    Gives enough time to finish a sentence without feeling rushed.
    num_digits      If set, expect exactly that many DTMF digits (key presses).
                    If None, accept any input (speech or DTMF).
    """
    gather = Gather(
        input="speech dtmf",
        action=action_url,
        method="POST",
        timeout=15,
        speech_timeout="3",
        language="en-US",
        barge_in=False,
    )
    if num_digits is not None:
        gather.num_digits(num_digits)
    return gather


def build_inbound_twiml(greeting: str) -> str:
    """Build TwiML response for incoming / outbound greeting."""
    process_url = f"{BASE_URL}/voice/process"
    response = VoiceResponse()

    gather = _make_gather(process_url)
    gather.say(greeting, voice="Polly.Raveena")
    response.append(gather)

    # ── Fallback ──────────────────────────────────────────────────────────────
    # If the caller never speaks within 15 s Twilio exits <Gather> and would
    # drop the call because there is nothing after it.  This prompt + redirect
    # loops the call back instead of hanging up.
    response.say(
        "I did not hear anything. Please go ahead and describe your symptoms.",
        voice="Polly.Raveena",
    )
    response.redirect(process_url, method="POST")
    return str(response)


def build_response_twiml(ai_response: str, end_call: bool = False) -> str:
    """Build TwiML for an AI mid-call response."""
    process_url = f"{BASE_URL}/voice/process"
    response = VoiceResponse()

    if end_call:
        response.say(ai_response, voice="Polly.Raveena")
        response.hangup()
    else:
        gather = _make_gather(process_url)
        gather.say(ai_response, voice="Polly.Raveena")
        response.append(gather)

        # ── Fallback ──────────────────────────────────────────────────────────
        # Caller did not respond within 15 s → nudge them and loop back.
        response.say(
            "Are you still there? Please go ahead whenever you are ready.",
            voice="Polly.Raveena",
        )
        response.redirect(process_url, method="POST")

    return str(response)


def build_outbound_twiml(greeting: str) -> str:
    """Build TwiML for outbound call when lead picks up."""
    return build_inbound_twiml(greeting)