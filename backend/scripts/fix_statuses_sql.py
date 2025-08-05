#!/usr/bin/env python3
"""
Script to fix invoice status values using raw SQL.
This script will standardize all status values to uppercase.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import engine

def check_current_statuses():
    """Check current status distribution"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Get count of each status
        result = db.execute(text("""
            SELECT status, COUNT(*) as count 
            FROM invoice_messages 
            GROUP BY status 
            ORDER BY count DESC
        """))
        
        print("📊 Current invoice status distribution:")
        print("=" * 40)
        for row in result:
            print(f"{row.status}: {row.count}")
        
    except Exception as e:
        print(f"❌ Error checking statuses: {e}")
    finally:
        db.close()

def fix_statuses():
    """Fix status values using raw SQL"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Update lowercase statuses to uppercase
        updates = [
            ("paid", "PAID"),
            ("marked_as_paid", "MARKED_AS_PAID"),
            ("sent", "SENT"),
            ("draft", "DRAFT")
        ]
        
        total_updated = 0
        for old_status, new_status in updates:
            result = db.execute(text("""
                UPDATE invoice_messages 
                SET status = :new_status 
                WHERE status = :old_status
            """), {"old_status": old_status, "new_status": new_status})
            
            updated_count = result.rowcount
            if updated_count > 0:
                print(f"🔄 Updated {updated_count} invoices: {old_status} → {new_status}")
                total_updated += updated_count
        
        # Commit the changes
        db.commit()
        print(f"✅ Successfully updated {total_updated} invoice statuses.")
        
    except Exception as e:
        print(f"❌ Error fixing statuses: {e}")
        db.rollback()
    finally:
        db.close()

def verify_fixes():
    """Verify that all statuses are now standardized"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Get count of each status
        result = db.execute(text("""
            SELECT status, COUNT(*) as count 
            FROM invoice_messages 
            GROUP BY status 
            ORDER BY count DESC
        """))
        
        print("📊 Status distribution after fixes:")
        print("=" * 40)
        for row in result:
            print(f"{row.status}: {row.count}")
        
        # Check for any non-standard statuses
        non_standard = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM invoice_messages 
            WHERE status NOT IN ('DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID')
        """)).fetchone()
        
        if non_standard.count > 0:
            print(f"⚠️  Found {non_standard.count} invoices with non-standard statuses.")
            
            # Show the non-standard statuses
            result = db.execute(text("""
                SELECT status, COUNT(*) as count 
                FROM invoice_messages 
                WHERE status NOT IN ('DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID')
                GROUP BY status
            """))
            
            for row in result:
                print(f"  {row.status}: {row.count}")
        else:
            print("✅ All invoice statuses are now standardized.")
        
    except Exception as e:
        print(f"❌ Error verifying fixes: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Invoice Status Fix Script")
    print("=" * 40)
    
    # Show current distribution
    check_current_statuses()
    print()
    
    # Fix statuses
    fix_statuses()
    print()
    
    # Verify the changes
    verify_fixes() 