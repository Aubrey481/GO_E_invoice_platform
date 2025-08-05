#!/usr/bin/env python3
"""
Script to clean up invoices with "unknown" status in the database.
This script will:
1. Find all invoices with "unknown" status
2. Display them for review
3. Delete them after confirmation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base, engine
from app.models.invoice_message_model import InvoiceMessage
from app.models.user_model import User

def check_unknown_status_invoices():
    """Check for invoices with 'unknown' status"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find all invoices with "unknown" status
        unknown_invoices = db.query(InvoiceMessage).filter(
            InvoiceMessage.status == "unknown"
        ).all()
        
        if not unknown_invoices:
            print("✅ No invoices with 'unknown' status found.")
            return []
        
        print(f"🔍 Found {len(unknown_invoices)} invoices with 'unknown' status:")
        print("=" * 80)
        
        for invoice in unknown_invoices:
            # Get user info
            user = db.query(User).filter(User.id == invoice.user_id).first()
            username = user.username if user else "Unknown User"
            
            print(f"ID: {invoice.id}")
            print(f"User: {username} (ID: {invoice.user_id})")
            print(f"Invoice Number: {invoice.invoice_number}")
            print(f"PayPal Invoice ID: {invoice.paypal_invoice_id}")
            print(f"Status: {invoice.status}")
            print(f"Created: {invoice.created_at}")
            print(f"Updated: {invoice.updated_at}")
            print("-" * 40)
        
        return unknown_invoices
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return []
    finally:
        db.close()

def delete_unknown_status_invoices():
    """Delete invoices with 'unknown' status"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find all invoices with "unknown" status
        unknown_invoices = db.query(InvoiceMessage).filter(
            InvoiceMessage.status == "unknown"
        ).all()
        
        if not unknown_invoices:
            print("✅ No invoices with 'unknown' status to delete.")
            return
        
        print(f"🗑️  Deleting {len(unknown_invoices)} invoices with 'unknown' status...")
        
        # Delete them
        for invoice in unknown_invoices:
            print(f"Deleting invoice {invoice.invoice_number} (ID: {invoice.id})")
            db.delete(invoice)
        
        # Commit the changes
        db.commit()
        print("✅ Successfully deleted all invoices with 'unknown' status.")
        
    except Exception as e:
        print(f"❌ Error deleting invoices: {e}")
        db.rollback()
    finally:
        db.close()

def check_all_statuses():
    """Check all invoice statuses in the database"""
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

if __name__ == "__main__":
    print("🧹 Invoice Status Cleanup Script")
    print("=" * 40)
    
    # First, show all statuses
    check_all_statuses()
    print()
    
    # Check for unknown status invoices
    unknown_invoices = check_unknown_status_invoices()
    
    if unknown_invoices:
        print()
        response = input("Do you want to delete these invoices? (y/N): ")
        if response.lower() in ['y', 'yes']:
            delete_unknown_status_invoices()
        else:
            print("❌ Deletion cancelled.")
    else:
        print("✅ No cleanup needed.") 