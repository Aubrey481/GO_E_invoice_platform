#!/usr/bin/env python3
"""
Script to fix invoices with "UNKNOWN" status in the database.
This script will:
1. Find all invoices with "UNKNOWN" status
2. Attempt to get their real status from PayPal
3. Update them with valid statuses or mark them for manual review
4. Clean up any remaining invalid statuses
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.database import Base, engine
from app.models.invoice_message_model import InvoiceMessage
from app.models.user_model import User
from app.service.invoice_service import PayPalAPI

def check_unknown_status_invoices():
    """Check for invoices with 'UNKNOWN' status"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find all invoices with "UNKNOWN" status (case insensitive)
        unknown_invoices = db.query(InvoiceMessage).filter(
            InvoiceMessage.status.ilike("unknown")
        ).all()
        
        if not unknown_invoices:
            print("✅ No invoices with 'UNKNOWN' status found.")
            return []
        
        print(f"🔍 Found {len(unknown_invoices)} invoices with 'UNKNOWN' status:")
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

def fix_unknown_status_invoices():
    """Fix invoices with 'UNKNOWN' status by getting real status from PayPal"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find all invoices with "UNKNOWN" status
        unknown_invoices = db.query(InvoiceMessage).filter(
            InvoiceMessage.status.ilike("unknown")
        ).all()
        
        if not unknown_invoices:
            print("✅ No invoices with 'UNKNOWN' status to fix.")
            return
        
        print(f"🔧 Fixing {len(unknown_invoices)} invoices with 'UNKNOWN' status...")
        
        fixed_count = 0
        failed_count = 0
        failed_invoices = []
        
        for invoice in unknown_invoices:
            try:
                print(f"Processing invoice {invoice.invoice_number} (ID: {invoice.id})...")
                
                # Try to get real status from PayPal
                paypal_status = PayPalAPI.get_invoice_status(invoice.paypal_invoice_id)
                
                if paypal_status and paypal_status.upper() in ['DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID']:
                    # Valid status found, update it
                    old_status = invoice.status
                    invoice.status = paypal_status.upper()
                    print(f"  ✅ Status updated: {old_status} → {invoice.status}")
                    fixed_count += 1
                else:
                    # Invalid status from PayPal, mark as DRAFT for manual review
                    old_status = invoice.status
                    invoice.status = "DRAFT"
                    print(f"  ⚠️  Invalid PayPal status '{paypal_status}', set to DRAFT for manual review")
                    print(f"  📝 Old status: {old_status} → New status: {invoice.status}")
                    fixed_count += 1
                    
            except Exception as e:
                print(f"  ❌ Failed to fix invoice {invoice.invoice_number}: {e}")
                failed_count += 1
                failed_invoices.append(invoice)
        
        # Commit the changes
        db.commit()
        print(f"\n📊 Fix Summary:")
        print(f"  ✅ Successfully fixed: {fixed_count}")
        print(f"  ❌ Failed to fix: {failed_count}")
        
        if failed_invoices:
            print(f"\n⚠️  Failed invoices that need manual review:")
            for invoice in failed_invoices:
                print(f"  - {invoice.invoice_number} (ID: {invoice.id})")
        
        return fixed_count, failed_count
        
    except Exception as e:
        print(f"❌ Error fixing invoices: {e}")
        db.rollback()
        return 0, 0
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

def clean_invalid_statuses():
    """Clean up any remaining invalid statuses by setting them to DRAFT"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Find invoices with invalid statuses
        invalid_statuses = db.query(InvoiceMessage).filter(
            ~InvoiceMessage.status.in_(['DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID'])
        ).all()
        
        if not invalid_statuses:
            print("✅ No invoices with invalid statuses found.")
            return 0
        
        print(f"🧹 Found {len(invalid_statuses)} invoices with invalid statuses:")
        for invoice in invalid_statuses:
            print(f"  - {invoice.invoice_number}: {invoice.status}")
        
        # Update them to DRAFT for manual review
        for invoice in invalid_statuses:
            old_status = invoice.status
            invoice.status = "DRAFT"
            print(f"  🔄 {invoice.invoice_number}: {old_status} → DRAFT")
        
        db.commit()
        print(f"✅ Successfully cleaned {len(invalid_statuses)} invalid statuses.")
        return len(invalid_statuses)
        
    except Exception as e:
        print(f"❌ Error cleaning invalid statuses: {e}")
        db.rollback()
        return 0
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Invoice Status Fix Script")
    print("=" * 40)
    
    # First, show all statuses
    check_all_statuses()
    print()
    
    # Check for unknown status invoices
    unknown_invoices = check_unknown_status_invoices()
    
    if unknown_invoices:
        print()
        response = input("Do you want to attempt to fix these invoices? (y/N): ")
        if response.lower() in ['y', 'yes']:
            fixed, failed = fix_unknown_status_invoices()
            
            if failed > 0:
                print(f"\n⚠️  {failed} invoices could not be fixed automatically.")
                print("These need manual review in PayPal.")
            
            # Clean up any remaining invalid statuses
            print("\n🧹 Cleaning up any remaining invalid statuses...")
            cleaned = clean_invalid_statuses()
            
            # Show final status distribution
            print("\n📊 Final status distribution:")
            check_all_statuses()
            
        else:
            print("❌ Fix operation cancelled.")
    else:
        print("✅ No cleanup needed.")
        
        # Still check for any other invalid statuses
        print("\n🧹 Checking for other invalid statuses...")
        cleaned = clean_invalid_statuses()
        
        if cleaned > 0:
            print("\n📊 Final status distribution:")
            check_all_statuses()
