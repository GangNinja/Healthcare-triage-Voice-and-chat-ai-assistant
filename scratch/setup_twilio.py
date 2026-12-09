import os
import sys
from twilio.rest import Client
from dotenv import load_dotenv

# Add current directory to path so we can import config
sys.path.append(os.getcwd())

from config.settings import (
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, 
    TWILIO_PHONE_NUMBER, BASE_URL
)

def setup_twilio():
    print(f"[START] Starting Twilio webhook configuration for {TWILIO_PHONE_NUMBER}...")
    print(f"Target Base URL: {BASE_URL}")
    
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # Find the incoming phone number SID
        incoming_numbers = client.incoming_phone_numbers.list(phone_number=TWILIO_PHONE_NUMBER)
        
        if not incoming_numbers:
            print(f"[ERROR] Could not find phone number {TWILIO_PHONE_NUMBER} in your Twilio account.")
            return

        number_sid = incoming_numbers[0].sid
        print(f"[OK] Found Number SID: {number_sid}")

        # Update the webhooks
        client.incoming_phone_numbers(number_sid).update(
            voice_url=f"{BASE_URL}/voice/inbound",
            voice_method="POST",
            status_callback=f"{BASE_URL}/voice/status",
            status_callback_method="POST"
        )
        
        print("\n[SUCCESS] Twilio webhooks updated:")
        print(f"   - Voice Webhook: {BASE_URL}/voice/inbound")
        print(f"   - Status Callback: {BASE_URL}/voice/status")
        
    except Exception as e:
        print(f"❌ Error during Twilio setup: {e}")

if __name__ == "__main__":
    setup_twilio()
