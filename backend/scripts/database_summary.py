#!/usr/bin/env python3
"""
Script to show a comprehensive summary of the database state.
This script will display:
1. Total number of invoices
2. Status distribution
3. User distribution
4. Recent activity
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import engine

def show_database_summary():
    """Show comprehensive database summary"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        print("📊 Database Summary")
        print("=" * 50)
        
        # Total invoices
        total_invoices = db.execute(text("SELECT COUNT(*) as count FROM invoice_messages")).fetchone()
        print(f"📋 Total Invoices: {total_invoices.count}")
        
        # Status distribution
        print("\n📈 Status Distribution:")
        print("-" * 30)
        result = db.execute(text("""
            SELECT status, COUNT(*) as count 
            FROM invoice_messages 
            GROUP BY status 
            ORDER BY count DESC
        """))
        
        for row in result:
            print(f"  {row.status}: {row.count}")
        
        # User distribution
        print("\n👥 User Distribution:")
        print("-" * 30)
        result = db.execute(text("""
            SELECT u.username, COUNT(i.id) as invoice_count
            FROM invoice_messages i
            JOIN users u ON i.user_id = u.id
            GROUP BY u.id, u.username
            ORDER BY invoice_count DESC
        """))
        
        for row in result:
            print(f"  {row.username}: {row.invoice_count} invoices")
        
        # Recent activity (last 7 days)
        print("\n🕒 Recent Activity (Last 7 Days):")
        print("-" * 30)
        result = db.execute(text("""
            SELECT 
                u.username,
                i.invoice_number,
                i.status,
                i.created_at
            FROM invoice_messages i
            JOIN users u ON i.user_id = u.id
            WHERE i.created_at >= datetime('now', '-7 days')
            ORDER BY i.created_at DESC
            LIMIT 10
        """))
        
        for row in result:
            print(f"  {row.username} - {row.invoice_number} ({row.status}) - {row.created_at}")
        
        # Database health check
        print("\n🔍 Database Health Check:")
        print("-" * 30)
        
        # Check for any remaining issues
        unknown_status = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM invoice_messages 
            WHERE status = 'unknown'
        """)).fetchone()
        
        if unknown_status.count > 0:
            print(f"  ⚠️  {unknown_status.count} invoices with 'unknown' status")
        else:
            print("  ✅ No invoices with 'unknown' status")
        
        # Check for non-standard statuses
        non_standard = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM invoice_messages 
            WHERE status NOT IN ('DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID')
        """)).fetchone()
        
        if non_standard.count > 0:
            print(f"  ⚠️  {non_standard.count} invoices with non-standard statuses")
        else:
            print("  ✅ All statuses are standardized")
        
        # Check for orphaned records
        orphaned = db.execute(text("""
            SELECT COUNT(*) as count 
            FROM invoice_messages i
            LEFT JOIN users u ON i.user_id = u.id
            WHERE u.id IS NULL
        """)).fetchone()
        
        if orphaned.count > 0:
            print(f"  ⚠️  {orphaned.count} orphaned invoice records")
        else:
            print("  ✅ No orphaned records")
        
        print("\n✅ Database cleanup completed successfully!")
        
    except Exception as e:
        print(f"❌ Error generating summary: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    show_database_summary() 