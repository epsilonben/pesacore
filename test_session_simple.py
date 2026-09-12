#!/usr/bin/env python3
"""
Simple test script for session API
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_session_api():
    print("🔐 Testing authentication...")
    
    # Login
    login_data = {"username": "admin", "password": "admin"}
    login_response = requests.post(f"{API_BASE}/auth/login/", json=login_data)
    
    if login_response.status_code == 200:
        login_result = login_response.json()
        print("✅ Login successful!")
        access_token = login_result['data']['access_token']
        print(f"Token: {access_token[:20]}...")
        
        # Test session creation
        print("\n📱 Testing session creation...")
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        session_data = {
            "device_name": "Test Device",
            "device_type": "desktop",
            "browser": "Chrome",
            "os": "Windows",
            "ip_address": "127.0.0.1",
            "location": "Test Location",
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        session_response = requests.post(
            f"{API_BASE}/user-sessions/sessions/",
            json=session_data,
            headers=headers
        )
        
        print(f"Session creation status: {session_response.status_code}")
        print(f"Response: {session_response.text}")
        
        if session_response.status_code in [200, 201]:
            print("✅ Session created successfully!")
            session_result = session_response.json()
            print(f"Session ID: {session_result.get('id')}")
            print(f"Session Key: {session_result.get('session_key')}")
            
            # Test update activity
            print("\n🔄 Testing update activity...")
            activity_response = requests.post(
                f"{API_BASE}/user-sessions/sessions/update_activity/",
                headers=headers
            )
            
            print(f"Update activity status: {activity_response.status_code}")
            print(f"Response: {activity_response.text}")
            
            if activity_response.status_code == 200:
                print("✅ Update activity successful!")
            else:
                print("❌ Update activity failed!")
        else:
            print("❌ Session creation failed!")
    else:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"Response: {login_response.text}")

if __name__ == "__main__":
    test_session_api()
