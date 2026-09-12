#!/usr/bin/env python3
"""
Test script to debug session creation issues
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_session_creation():
    """Test session creation with proper authentication"""
    
    # First, let's try to login to get a token
    login_data = {
        "username": "admin",  # Replace with actual username
        "password": "admin"   # Replace with actual password
    }
    
    print("🔐 Attempting to login...")
    try:
        login_response = requests.post(f"{API_BASE}/auth/login/", json=login_data)
        print(f"Login status: {login_response.status_code}")
        
        if login_response.status_code == 200:
            token_data = login_response.json()
            access_token = token_data.get('access')
            print(f"✅ Login successful, token: {access_token[:20]}...")
            
            # Now test session creation
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            # Test device info
            device_info = {
                "device_name": "Test Device",
                "device_type": "desktop",
                "browser": "Chrome",
                "os": "Windows",
                "ip_address": "127.0.0.1",
                "location": "Test Location",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            print("\n📱 Testing session creation...")
            print(f"Device info: {json.dumps(device_info, indent=2)}")
            
            session_response = requests.post(
                f"{API_BASE}/user-sessions/sessions/",
                json=device_info,
                headers=headers
            )
            
            print(f"Session creation status: {session_response.status_code}")
            print(f"Response: {session_response.text}")
            
            if session_response.status_code == 201:
                print("✅ Session created successfully!")
                session_data = session_response.json()
                print(f"Session ID: {session_data.get('id')}")
                print(f"Session Key: {session_data.get('session_key')}")
                
                # Test update activity
                print("\n🔄 Testing update activity...")
                activity_response = requests.post(
                    f"{API_BASE}/user-sessions/sessions/update_activity/",
                    headers=headers
                )
                print(f"Update activity status: {activity_response.status_code}")
                print(f"Response: {activity_response.text}")
                
            else:
                print("❌ Session creation failed!")
                print(f"Error details: {session_response.text}")
                
        else:
            print(f"❌ Login failed: {login_response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API. Make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_session_creation()
