#!/usr/bin/env python3
"""
Migration script to add notification_email field to users table and set default values
"""

import sys
import os

# Add the parent directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, Base, engine
from sqlalchemy import text

def migrate_add_notification_email():
    """Add notification_email column to users table and set default values"""
    print("🔄 Starting migration: Add notification_email field...")
    
    db = SessionLocal()
    try:
        # Check if column already exists
        result = db.execute(text("PRAGMA table_info(users)"))
        columns = [row[1] for row in result.fetchall()]
        
        if 'notification_email' not in columns:
            # Add the new column
            db.execute(text("ALTER TABLE users ADD COLUMN notification_email TEXT"))
            db.commit()
            print("✅ Added notification_email column to users table")
        else:
            print("⚠️  notification_email column already exists")
        
        # Set notification_email to login email for all users
        print("\n🔄 Setting notification_email to login email for all users...")
        
        # Get all users
        users_result = db.execute(text("SELECT id, email FROM users"))
        users = users_result.fetchall()
        
        updated_count = 0
        for user_id, email in users:
            # Update notification_email to login email
            db.execute(
                text("UPDATE users SET notification_email = :email WHERE id = :user_id"),
                {"email": email, "user_id": user_id}
            )
            updated_count += 1
            print(f"  ✅ User {user_id}: {email}")
        
        db.commit()
        print(f"\n✅ Updated {updated_count} users with notification email")
            
        # Show current table structure
        result = db.execute(text("PRAGMA table_info(users)"))
        print("\n📋 Current users table structure:")
        for row in result.fetchall():
            print(f"  - {row[1]} ({row[2]})")
        
        # Show updated users
        print("\n📋 Updated users:")
        users_result = db.execute(text("SELECT id, email, username, notification_email FROM users"))
        for user_id, email, username, notification_email in users_result.fetchall():
            print(f"  - User {user_id}: {username} ({email}) -> Notification: {notification_email}")
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate_add_notification_email() 