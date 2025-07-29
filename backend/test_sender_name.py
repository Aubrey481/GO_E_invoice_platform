#!/usr/bin/env python3
"""
Test the new sender name
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_sender_name():
    """Test the new sender name"""
    base_url = "http://localhost:5020"
    
    print("🧪 Testing New Sender Name...")
    
    # Login
    login_data = {
        "email": "test1@example.com",
        "password": "password123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/login", json=login_data)
        if login_response.status_code == 200:
            login_result = login_response.json()
            access_token = login_result.get('access_token')
            print("✅ Login successful!")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Test email service
    print("\n📧 Testing email with new sender name...")
    try:
        # Use the email from environment variables for testing
        test_email = os.getenv('EMAIL_USERNAME', 'test@example.com')
        
        test_email_data = {
            "notification_email": test_email
        }
        
        print(f"📧 Sending test email to: {test_email}")
        
        email_response = requests.post(f"{base_url}/invoice/test-email", headers=headers, json=test_email_data)
        
        if email_response.status_code == 200:
            email_result = email_response.json()
            print("✅ Test email sent successfully!")
            print(f"   Message: {email_result.get('message')}")
            print(f"   Email: {email_result['data'].get('notification_email')}")
            print(f"   User: {email_result['data'].get('user_name')}")
            print("📧 Check your email - sender should now show as 'Go E-invoice'")
                
        else:
            print(f"❌ Test email failed: {email_response.status_code}")
            print(f"   Response: {email_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing email: {e}")
        return False
    
    print("\n✅ Sender name test completed!")
    print("📧 Check your email inbox - the sender should now display as 'Go E-invoice'")
    return True

def main():
    print("=" * 60)
    print("🧪 SENDER NAME TEST")
    print("=" * 60)
    
    try:
        success = test_sender_name()
        if success:
            print("\n✅ Test completed! Check your email for the new sender name.")
        else:
            print("\n❌ Test failed!")
    except Exception as e:
        print(f"\n❌ Test execution failed: {e}")

if __name__ == "__main__":
    main() 