#!/usr/bin/env python3
"""
Test SMTP configuration script
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

def test_smtp_configuration():
    """Test SMTP configuration"""
    print("🧪 Testing SMTP Configuration...")
    
    # Get SMTP settings from environment
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    email_username = os.getenv('EMAIL_USERNAME')
    email_password = os.getenv('EMAIL_PASSWORD')
    
    print(f"📧 SMTP Server: {smtp_server}:{smtp_port}")
    print(f"📧 Username: {email_username}")
    print(f"📧 Password: {'*' * len(email_password) if email_password else 'Not set'}")
    
    if not email_username or not email_password:
        print("❌ Email credentials not configured!")
        print("📝 Please create a .env file with your email credentials")
        print("📖 See EMAIL_SETUP_GUIDE.md for instructions")
        return False
    
    try:
        # Create test email
        msg = MIMEMultipart()
        msg['From'] = email_username
        msg['To'] = email_username  # Send to yourself for testing
        msg['Subject'] = f'SMTP Test - Go E-invoice ({datetime.now().strftime("%Y-%m-%d %H:%M:%S")})'
        
        body = f"""Hello,

This is a test email to verify your SMTP configuration.

Test Details:
- SMTP Server: {smtp_server}
- Port: {smtp_port}
- Username: {email_username}
- Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

If you receive this email, your SMTP configuration is working correctly!

Best regards,
Go E-invoice System
"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        print("🔄 Connecting to SMTP server...")
        
        # Connect to SMTP server
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            print("✅ Connected to SMTP server")
            
            # Start TLS
            server.starttls()
            print("✅ TLS started")
            
            # Login
            server.login(email_username, email_password)
            print("✅ Login successful")
            
            # Send email
            server.send_message(msg)
            print("✅ Email sent successfully!")
            
            print(f"📧 Test email sent to: {email_username}")
            print("📧 Check your inbox (and spam folder) for the test email")
            
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        print("💡 For Gmail users:")
        print("   1. Enable 2-Factor Authentication")
        print("   2. Generate an App Password")
        print("   3. Use the app password instead of your regular password")
        return False
        
    except smtplib.SMTPConnectError as e:
        print(f"❌ Connection failed: {e}")
        print("💡 Check your SMTP server and port settings")
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("=" * 60)
    print("🧪 SMTP CONFIGURATION TEST")
    print("=" * 60)
    
    try:
        success = test_smtp_configuration()
        if success:
            print("\n✅ SMTP configuration test completed successfully!")
            print("📧 You should receive a test email shortly")
        else:
            print("\n❌ SMTP configuration test failed!")
            print("📖 Please check EMAIL_SETUP_GUIDE.md for troubleshooting")
    except Exception as e:
        print(f"\n❌ Test execution failed: {e}")

if __name__ == "__main__":
    main() 