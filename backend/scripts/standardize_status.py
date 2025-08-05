#!/usr/bin/env python3
"""
Script to standardize invoice status values in the database.
This script will:
1. Show current status distribution
2. Standardize lowercase statuses to uppercase
3. Ensure all statuses follow the expected format
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base, engine
from app.models.invoice_message_model import InvoiceMessage

def check_status_distribution():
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

def standardize_statuses():
    """Standardize status values to uppercase"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find invoices with lowercase statuses
        lowercase_invoices = db.query(InvoiceMessage).filter(
            InvoiceMessage.status.in_(['paid', 'marked_as_paid', 'sent', 'draft'])
        ).all()
        
        if not lowercase_invoices:
            print("✅ No invoices with lowercase statuses found.")
            return
        
        print(f"🔄 Found {len(lowercase_invoices)} invoices with lowercase statuses:")
        print("=" * 60)
        
        for invoice in lowercase_invoices:
            old_status = invoice.status
            new_status = old_status.upper()
            print(f"ID: {invoice.id}, Invoice: {invoice.invoice_number}")
            print(f"  Status: {old_status} → {new_status}")
            invoice.status = new_status
        
        # Commit the changes
        db.commit()
        print(f"✅ Successfully standardized {len(lowercase_invoices)} invoice statuses.")
        
    except Exception as e:
        print(f"❌ Error standardizing statuses: {e}")
        db.rollback()
    finally:
        db.close()

def verify_standardization():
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
        
        print("📊 Status distribution after standardization:")
        print("=" * 40)
        for row in result:
            print(f"{row.status}: {row.count}")
        
        # Check for any non-standard statuses
        non_standard = db.query(InvoiceMessage).filter(
            ~InvoiceMessage.status.in_(['DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID'])
        ).all()
        
        if non_standard:
            print(f"⚠️  Found {len(non_standard)} invoices with non-standard statuses:")
            for invoice in non_standard:
                print(f"  ID: {invoice.id}, Status: {invoice.status}")
        else:
            print("✅ All invoice statuses are now standardized.")
        
    except Exception as e:
        print(f"❌ Error verifying standardization: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Invoice Status Standardization Script")
    print("=" * 40)
    
    # Show current distribution
    check_status_distribution()
    print()
    
    # Standardize statuses
    standardize_statuses()
    print()
    
    # Verify the changes
    verify_standardization() 