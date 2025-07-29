#!/usr/bin/env python3
"""
Test payment notification email sending
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_payment_notification():
    """Test payment notification email sending"""
    base_url = "http://localhost:5020"
    
    print("🧪 Testing Payment Notification...")
    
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
    
    # Test payment notification directly
    print("\n📧 Testing payment notification...")
    try:
        # Create test invoice data
        test_invoice_data = {
            "invoice_number": "TEST-PAYMENT-001",
            "customer_name": "Test Customer",
            "total_amount": "100.00"
        }
        
        # Use the notification email from environment
        notification_email = os.getenv('EMAIL_USERNAME', 'test@example.com')
        
        print(f"📧 Sending payment notification to: {notification_email}")
        
        # Call the payment confirmation email directly
        from app.service.email_service import email_service
        
        # Reload configuration
        email_service.setup_email_config()
        
        success = email_service.send_payment_confirmation_email(
            user_name="Test User",
            user_email=notification_email,
            invoice_data=test_invoice_data
        )
        
        if success:
            print("✅ Payment notification sent successfully!")
            print("📧 Check your email inbox for the payment confirmation")
        else:
            print("❌ Payment notification failed!")
            
    except Exception as e:
        print(f"❌ Error testing payment notification: {e}")
        return False
    
    print("\n✅ Payment notification test completed!")
    return True

def main():
    print("=" * 60)
    print("🧪 PAYMENT NOTIFICATION TEST")
    print("=" * 60)
    
    try:
        success = test_payment_notification()
        if success:
            print("\n✅ Test completed! Check your email inbox.")
        else:
            print("\n❌ Test failed!")
    except Exception as e:
        print(f"\n❌ Test execution failed: {e}")

if __name__ == "__main__":
    main() 