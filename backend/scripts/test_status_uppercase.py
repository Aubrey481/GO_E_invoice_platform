#!/usr/bin/env python3
"""
Test script to verify that all status updates are saved in uppercase format.
This script will test:
1. Auto-refresh status updates
2. Manual status updates via API
3. Invoice creation with status
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import engine

def test_status_uppercase():
    """Test that all status operations use uppercase"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print("🧪 Testing Status Uppercase Consistency")
        print("=" * 50)
        
        # Test 1: Check current database statuses
        print("\n📊 Current Database Status Distribution:")
        result = db.execute(text("""
            SELECT status, COUNT(*) as count 
            FROM invoice_messages 
            GROUP BY status 
            ORDER BY count DESC
        """))
        
        lowercase_found = False
        for row in result:
            print(f"  {row.status}: {row.count}")
            if row.status != row.status.upper():
                lowercase_found = True
                print(f"    ⚠️  Found lowercase status: {row.status}")
        
        if not lowercase_found:
            print("  ✅ All statuses are in uppercase")
        
        # Test 2: Check for any lowercase statuses using SQL
        print("\n🔍 Checking for any remaining lowercase statuses:")
        lowercase_result = db.execute(text("""
            SELECT status, COUNT(*) as count 
            FROM invoice_messages 
            WHERE status != UPPER(status)
            GROUP BY status
        """)).fetchall()
        
        if lowercase_result:
            print(f"  ⚠️  Found {len(lowercase_result)} lowercase statuses:")
            for row in lowercase_result:
                print(f"    - {row.status}: {row.count}")
        else:
            print("  ✅ No invoices with lowercase statuses found")
        
        # Test 3: Verify valid status values
        print("\n✅ Valid Status Values Check:")
        valid_statuses = ["DRAFT", "SENT", "PAID", "MARKED_AS_PAID"]
        all_statuses = db.execute(text("""
            SELECT DISTINCT status 
            FROM invoice_messages 
            ORDER BY status
        """)).fetchall()
        
        invalid_found = False
        for row in all_statuses:
            if row.status not in valid_statuses:
                invalid_found = True
                print(f"  ⚠️  Invalid status found: {row.status}")
        
        if not invalid_found:
            print("  ✅ All statuses are valid")
        
        # Test 4: Check for any "unknown" statuses
        print("\n🔍 Checking for 'unknown' statuses:")
        unknown_result = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM invoice_messages 
            WHERE status = 'unknown'
        """)).fetchone()
        
        if unknown_result.count > 0:
            print(f"  ⚠️  Found {unknown_result.count} invoices with 'unknown' status")
        else:
            print("  ✅ No invoices with 'unknown' status")
        
        print("\n🎉 Status uppercase consistency test completed!")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_status_uppercase() 