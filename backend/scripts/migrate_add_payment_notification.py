#!/usr/bin/env python3
"""
Migration script to add payment_notification_sent column to invoice_messages table
"""

import sqlite3
import os
from datetime import datetime

def migrate_add_payment_notification():
    """Add payment_notification_sent column to invoice_messages table"""
    
    # Database path
    db_path = "data/e_invoice.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        return False
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔄 Starting migration: Add payment_notification_sent column")
        
        # Check if column already exists
        cursor.execute("PRAGMA table_info(invoice_messages)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'payment_notification_sent' in columns:
            print("✅ Column 'payment_notification_sent' already exists")
            return True
        
        # Add the new column
        print("📝 Adding payment_notification_sent column...")
        cursor.execute("""
            ALTER TABLE invoice_messages 
            ADD COLUMN payment_notification_sent DATETIME
        """)
        
        # Commit changes
        conn.commit()
        
        print("✅ Successfully added payment_notification_sent column")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(invoice_messages)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'payment_notification_sent' in columns:
            print("✅ Column verification successful")
        else:
            print("❌ Column verification failed")
            return False
        
        # Show table structure
        print("\n📋 Updated table structure:")
        cursor.execute("PRAGMA table_info(invoice_messages)")
        for column in cursor.fetchall():
            print(f"   - {column[1]} ({column[2]})")
        
        conn.close()
        print("\n✅ Migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        if 'conn' in locals():
            conn.close()
        return False

def main():
    print("=" * 60)
    print("🔄 PAYMENT NOTIFICATION MIGRATION")
    print("=" * 60)
    
    success = migrate_add_payment_notification()
    
    if success:
        print("\n✅ Migration completed successfully!")
        print("📧 Payment notifications will now be tracked to avoid duplicates")
    else:
        print("\n❌ Migration failed!")

if __name__ == "__main__":
    main() 