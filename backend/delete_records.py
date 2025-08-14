#!/usr/bin/env python3
"""
Script to delete invoice_messages with id >= 72 and users with id >= 15 from e_invoice.db
"""

import sqlite3
import os
from datetime import datetime

def backup_database(db_path):
    """Create a backup of the database before deletion"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{db_path}.backup_{timestamp}"
    
    print(f"Creating backup: {backup_path}")
    with open(db_path, 'rb') as source:
        with open(backup_path, 'wb') as target:
            target.write(source.read())
    
    print(f"✅ Backup created successfully: {backup_path}")
    return backup_path

def delete_records(db_path):
    """Delete the specified records from the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # Get counts before deletion
        cursor.execute("SELECT COUNT(*) FROM users WHERE id >= 15;")
        users_to_delete = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM invoice_messages WHERE id >= 72;")
        invoice_messages_to_delete = cursor.fetchone()[0]
        
        print(f"Records to be deleted:")
        print(f"  - Users with id >= 15: {users_to_delete}")
        print(f"  - Invoice messages with id >= 72: {invoice_messages_to_delete}")
        
        # Start transaction
        conn.execute("BEGIN TRANSACTION;")
        
        # Delete invoice_messages first (due to foreign key constraints)
        print("\n🗑️  Deleting invoice_messages with id >= 72...")
        cursor.execute("DELETE FROM invoice_messages WHERE id >= 72;")
        deleted_invoice_messages = cursor.rowcount
        print(f"✅ Deleted {deleted_invoice_messages} invoice_messages")
        
        # Delete users
        print("\n🗑️  Deleting users with id >= 15...")
        cursor.execute("DELETE FROM users WHERE id >= 15;")
        deleted_users = cursor.rowcount
        print(f"✅ Deleted {deleted_users} users")
        
        # Commit transaction
        conn.commit()
        print("\n✅ Transaction committed successfully!")
        
        # Verify deletion
        cursor.execute("SELECT COUNT(*) FROM users;")
        remaining_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM invoice_messages;")
        remaining_invoice_messages = cursor.fetchone()[0]
        
        print(f"\n📊 Final counts:")
        print(f"  - Remaining users: {remaining_users}")
        print(f"  - Remaining invoice_messages: {remaining_invoice_messages}")
        
    except Exception as e:
        print(f"❌ Error during deletion: {e}")
        conn.rollback()
        print("🔄 Transaction rolled back")
        raise
    finally:
        conn.close()

def main():
    db_path = "data/e_invoice.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        return
    
    print("🚀 Starting database cleanup...")
    print(f"Database: {db_path}")
    
    # Create backup
    backup_path = backup_database(db_path)
    
    # Confirm deletion
    print(f"\n⚠️  WARNING: This will delete:")
    print(f"  - All invoice_messages with id >= 72")
    print(f"  - All users with id >= 15")
    print(f"  - A backup has been created at: {backup_path}")
    
    response = input("\nDo you want to proceed? (yes/no): ").lower().strip()
    
    if response in ['yes', 'y']:
        try:
            delete_records(db_path)
            print("\n🎉 Database cleanup completed successfully!")
        except Exception as e:
            print(f"\n❌ Database cleanup failed: {e}")
            print(f"💾 You can restore from backup: {backup_path}")
    else:
        print("❌ Operation cancelled")
        print(f"💾 Backup remains available at: {backup_path}")

if __name__ == "__main__":
    main()
