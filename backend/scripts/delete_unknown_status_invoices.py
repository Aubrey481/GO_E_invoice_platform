#!/usr/bin/env python3
"""
Simple script to delete all invoices with "UNKNOWN" status from the database.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base, engine
from app.models.invoice_message_model import InvoiceMessage
from app.models.user_model import User

def delete_unknown_status_invoices():
    """Delete all invoices with 'UNKNOWN' status"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find all invoices with "UNKNOWN" status (case insensitive)
        unknown_invoices = db.query(InvoiceMessage).filter(
            InvoiceMessage.status.ilike("unknown")
        ).all()
        
        if not unknown_invoices:
            print("✅ No invoices with 'UNKNOWN' status found.")
            return
        
        print(f"🗑️  Found {len(unknown_invoices)} invoices with 'UNKNOWN' status to delete:")
        print("=" * 60)
        
        for invoice in unknown_invoices:
            # Get user info
            user = db.query(User).filter(User.id == invoice.user_id).first()
            username = user.username if user else "Unknown User"
            
            print(f"  - ID: {invoice.id}")
            print(f"    User: {username}")
            print(f"    Invoice Number: {invoice.invoice_number}")
            print(f"    PayPal Invoice ID: {invoice.paypal_invoice_id}")
            print(f"    Status: {invoice.status}")
            print(f"    Created: {invoice.created_at}")
            print()
        
        # Confirm deletion
        response = input("Do you want to DELETE these invoices? (yes/no): ")
        if response.lower() != "yes":
            print("❌ Deletion cancelled.")
            return
        
        # Delete the invoices
        deleted_count = 0
        for invoice in unknown_invoices:
            print(f"🗑️  Deleting invoice {invoice.invoice_number} (ID: {invoice.id})...")
            db.delete(invoice)
            deleted_count += 1
        
        # Commit the changes
        db.commit()
        print(f"✅ Successfully deleted {deleted_count} invoices with 'UNKNOWN' status.")
        
        # Show updated status distribution
        print("\n📊 Updated invoice status distribution:")
        print("=" * 40)
        result = db.execute(text("""
            SELECT status, COUNT(*) as count 
            FROM invoice_messages 
            GROUP BY status 
            ORDER BY count DESC
        """))
        
        for row in result:
            print(f"{row.status}: {row.count}")
        
    except Exception as e:
        print(f"❌ Error deleting invoices: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🗑️  Delete UNKNOWN Status Invoices Script")
    print("=" * 50)
    delete_unknown_status_invoices()
