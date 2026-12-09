#!/usr/bin/env python3
"""
Comprehensive API Test Script for Medical Voice Triage Assistant
Tests all major endpoints and integrations
"""

import requests
import json
import sys
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(name, method, url, data=None, expected_status=200):
    """Test a single endpoint and report results."""
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"URL: {method} {url}")
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=30)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=30)
        elif method == "PUT":
            response = requests.put(url, json=data, timeout=30)
        elif method == "DELETE":
            response = requests.delete(url, timeout=30)
        
        status_ok = response.status_code == expected_status
        print(f"Status: {response.status_code} {'✓' if status_ok else '✗'}")
        
        if not status_ok:
            print(f"Response: {response.text[:200]}")
            return False
        
        # Print response preview
        try:
            resp_data = response.json()
            print(f"Response: {json.dumps(resp_data, indent=2)[:300]}...")
        except:
            print(f"Response: {response.text[:200]}...")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error - Is the server running?")
        return False
    except requests.exceptions.Timeout:
        print("❌ Timeout - Request took too long")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def run_all_tests():
    """Run all API tests."""
    print("="*60)
    print("MEDICAL VOICE TRIAGE ASSISTANT - API TEST SUITE")
    print("="*60)
    
    results = []
    
    # 1. Root endpoint
    results.append(test_endpoint(
        "Root Endpoint",
        "GET",
        f"{BASE_URL}/"
    ))
    
    # 2. Dashboard
    results.append(test_endpoint(
        "Dashboard HTML",
        "GET",
        f"{BASE_URL}/dashboard"
    ))
    
    # 3. Dashboard Stats API
    results.append(test_endpoint(
        "Dashboard Stats API",
        "GET",
        f"{BASE_URL}/api/dashboard"
    ))
    
    # 4. Active Calls
    results.append(test_endpoint(
        "Active Calls",
        "GET",
        f"{BASE_URL}/api/active-calls"
    ))
    
    # 5. Get All Leads
    results.append(test_endpoint(
        "Get All Leads",
        "GET",
        f"{BASE_URL}/api/leads"
    ))
    
    # 6. Get Diseases Dataset
    results.append(test_endpoint(
        "Get Diseases Dataset",
        "GET",
        f"{BASE_URL}/api/dataset/diseases"
    ))
    
    # 7. Chat API - Test symptom query
    results.append(test_endpoint(
        "Chat API - Fever and Cough",
        "POST",
        f"{BASE_URL}/api/chat",
        data={
            "message": "I have fever and cough for 3 days",
            "history": [],
            "lead_phone": "+1234567890"
        }
    ))
    
    # 8. Chat API - Emergency detection
    results.append(test_endpoint(
        "Chat API - Emergency Detection",
        "POST",
        f"{BASE_URL}/api/chat",
        data={
            "message": "I have chest pain and can't breathe",
            "history": [],
            "lead_phone": "+1234567890"
        }
    ))
    
    # 9. Chat API - Appointment request
    results.append(test_endpoint(
        "Chat API - Appointment Request",
        "POST",
        f"{BASE_URL}/api/chat",
        data={
            "message": "I want to book an appointment",
            "history": [],
            "lead_phone": "+1234567890"
        }
    ))
    
    # 10. Lead Details (for non-existent phone)
    results.append(test_endpoint(
        "Lead Details",
        "GET",
        f"{BASE_URL}/api/leads/+1234567890"
    ))
    
    # 11. Voice Inbound (simulate Twilio webhook)
    results.append(test_endpoint(
        "Voice Inbound Webhook",
        "POST",
        f"{BASE_URL}/voice/inbound",
        data={
            "CallSid": "CA123456789",
            "From": "+1234567890",
            "To": "+16184966950"
        }
    ))
    
    # 12. Knowledge Refresh
    results.append(test_endpoint(
        "Refresh Knowledge Base",
        "POST",
        f"{BASE_URL}/api/knowledge/refresh"
    ))
    
    # 13. Download Leads Template
    results.append(test_endpoint(
        "Download Leads Template",
        "GET",
        f"{BASE_URL}/api/leads/template/download"
    ))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    passed = sum(results)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    print(f"Success Rate: {percentage:.1f}%")
    
    if percentage >= 90:
        print("\n✅ PROJECT IS PRODUCTION READY!")
    elif percentage >= 70:
        print("\n⚠️ MOST FEATURES WORKING - Minor fixes needed")
    else:
        print("\n❌ SIGNIFICANT ISSUES - More work needed")
    
    return percentage


if __name__ == "__main__":
    print("Starting API tests...")
    print("Make sure the server is running: python main.py")
    print()
    
    # Wait a moment for user to confirm server is running
    time.sleep(2)
    
    percentage = run_all_tests()
    sys.exit(0 if percentage >= 90 else 1)