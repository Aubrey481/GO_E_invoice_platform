#!/usr/bin/env python3
"""
Test Users Setup Script for Team Development

This script creates test users in the database for team development purposes.
This ensures all team members have the same test accounts to work with.

Usage:
    python scripts/setup_test_users.py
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

def create_test_users():
    """Create test users in the database."""
    print("🔄 Setting up test users...")
    print()
    
    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Define test users
        test_users = [
            {
                "email": "test1@example.com",
                "username": "testuser1",
                "password": "password123"
            },
            {
                "email": "test2@example.com", 
                "username": "testuser2",
                "password": "password123"
            },
            {
                "email": "admin@example.com",
                "username": "admin",
                "password": "password123"
            },
            {
                "email": "demo@example.com",
                "username": "demo",
                "password": "password123"
            }
        ]
        
        created_count = 0
        existing_count = 0
        
        for user_data in test_users:
            # Check if user already exists
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            
            if existing_user:
                print(f"⚠️  User {user_data['email']} already exists (ID: {existing_user.id})")
                existing_count += 1
            else:
                # Create new user
                hashed_password = hash_password(user_data["password"])
                new_user = User(
                    email=user_data["email"],
                    username=user_data["username"],
                    hashed_password=hashed_password
                )
                db.add(new_user)
                created_count += 1
                print(f"✅ Created user {user_data['email']} (ID: {new_user.id})")
        
        # Commit all changes
        db.commit()
        
        print()
        print(f"📊 Setup Summary:")
        print(f"   ✅ Created: {created_count} new users")
        print(f"   ⚠️  Existing: {existing_count} users already existed")
        print()
        print("🔐 All test users can login with:")
        print("   Email: their email address")
        print("   Password: password123")
        print()
        print("📋 Test Users:")
        for user_data in test_users:
            print(f"   - {user_data['email']} ({user_data['username']})")
        
    except Exception as e:
        print(f"❌ Error setting up test users: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def main():
    """Main function to run the test users setup script."""
    print("=" * 60)
    print("👥 TEST USERS SETUP SCRIPT FOR TEAM DEVELOPMENT")
    print("=" * 60)
    print()
    print("This script will create test users in the database.")
    print("These users are intended for team development only.")
    print()
    
    # Ask for confirmation
    response = input("Do you want to continue? (y/N): ").strip().lower()
    
    if response not in ['y', 'yes']:
        print("❌ Operation cancelled.")
        return
    
    print()
    
    try:
        create_test_users()
        print()
        print("🎉 Test users setup completed successfully!")
        
    except Exception as e:
        print(f"❌ Failed to setup test users: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 