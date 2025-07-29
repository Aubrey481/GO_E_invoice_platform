#!/usr/bin/env python3
"""
Email setup helper script
"""

import os
import sys

def create_env_file():
    """Create .env file with email configuration"""
    env_content = """# PayPal API Configuration
PAYPAL_CLIENT_ID=your_paypal_client_id_here
PAYPAL_CLIENT_SECRET=your_paypal_client_secret_here

# Email SMTP Configuration
# Choose one of the following configurations:

# Option 1: Gmail SMTP (Recommended for testing)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password

# Option 2: Outlook/Hotmail SMTP
# SMTP_SERVER=smtp-mail.outlook.com
# SMTP_PORT=587
# EMAIL_USERNAME=your-email@outlook.com
# EMAIL_PASSWORD=your-password

# Option 3: Yahoo SMTP
# SMTP_SERVER=smtp.mail.yahoo.com
# SMTP_PORT=587
# EMAIL_USERNAME=your-email@yahoo.com
# EMAIL_PASSWORD=your-app-password

# Note: For Gmail, you need to:
# 1. Enable 2-factor authentication
# 2. Generate an "App Password" from Google Account settings
# 3. Use the app password instead of your regular password
"""
    
    env_file = ".env"
    
    if os.path.exists(env_file):
        print(f"⚠️  {env_file} already exists!")
        response = input("Do you want to overwrite it? (y/N): ")
        if response.lower() != 'y':
            print("Setup cancelled.")
            return False
    
    try:
        with open(env_file, 'w') as f:
            f.write(env_content)
        print(f"✅ Created {env_file} file")
        print("📝 Please edit the file with your actual email credentials")
        return True
    except Exception as e:
        print(f"❌ Error creating {env_file}: {e}")
        return False

def main():
    print("=" * 60)
    print("📧 EMAIL SETUP HELPER")
    print("=" * 60)
    
    print("This script will help you set up email configuration.")
    print()
    
    # Check if .env exists
    if os.path.exists(".env"):
        print("📁 .env file already exists")
        response = input("Do you want to recreate it? (y/N): ")
        if response.lower() == 'y':
            create_env_file()
    else:
        print("📁 .env file not found")
        response = input("Do you want to create it? (Y/n): ")
        if response.lower() != 'n':
            create_env_file()
    
    print()
    print("📖 Next steps:")
    print("1. Edit the .env file with your email credentials")
    print("2. Run: python test_smtp_config.py")
    print("3. Restart the backend server: python run.py")
    print("4. Test email sending through the application")
    print()
    print("📚 For detailed instructions, see: EMAIL_SETUP_GUIDE.md")

if __name__ == "__main__":
    main() 