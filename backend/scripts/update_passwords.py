#!/usr/bin/env python3
"""
Password Update Script for Team Development

This script updates all user passwords in the database to a standard password
for team development purposes. This ensures all team members can access the
same test accounts after pulling the latest code.

Usage:
    python scripts/update_passwords.py

Default password: password123
"""

import sys
import os

# Add the parent directory to the Python path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, Base, engine
from app.models.user_model import User
from app.security.password_utils import hash_password
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def update_all_passwords(new_password="password123"):
    """
    Update all user passwords in the database to the specified password.
    
    Args:
        new_password (str): The new password to set for all users
    """
    print("🔄 Starting password update process...")
    print(f"📝 New password for all users: {new_password}")
    print()
    
    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Get all users
        users = db.query(User).all()
        
        if not users:
            print("❌ No users found in the database.")
            print("💡 Please create some users first using the signup functionality.")
            return
        
        print(f"👥 Found {len(users)} users in the database:")
        print()
        
        updated_count = 0
        for user in users:
            print(f"  - {user.email} (ID: {user.id})")
            
            # Hash the new password
            new_hashed_password = hash_password(new_password)
            
            # Update the user's password
            user.hashed_password = new_hashed_password
            updated_count += 1
        
        # Commit all changes
        db.commit()
        
        print()
        print(f"✅ Successfully updated {updated_count} user passwords!")
        print()
        print("📋 Updated users can now login with:")
        print(f"   Email: their registered email")
        print(f"   Password: {new_password}")
        print()
        print("🔐 For production, each user should change their password after first login.")
        
    except Exception as e:
        print(f"❌ Error updating passwords: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def main():
    """Main function to run the password update script."""
    print("=" * 60)
    print("🔐 PASSWORD UPDATE SCRIPT FOR TEAM DEVELOPMENT")
    print("=" * 60)
    print()
    print("This script will update ALL user passwords in the database.")
    print("This is intended for team development only.")
    print()
    
    # Ask for confirmation
    response = input("Do you want to continue? (y/N): ").strip().lower()
    
    if response not in ['y', 'yes']:
        print("❌ Operation cancelled.")
        return
    
    print()
    
    # Ask for custom password (optional)
    custom_password = input("Enter new password for all users (or press Enter for default 'password123'): ").strip()
    
    if not custom_password:
        custom_password = "password123"
    
    print()
    
    try:
        update_all_passwords(custom_password)
        print()
        print("🎉 Password update completed successfully!")
        
    except Exception as e:
        print(f"❌ Failed to update passwords: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 