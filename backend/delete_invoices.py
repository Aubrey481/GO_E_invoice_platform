#!/usr/bin/env python3
"""
Script to delete invoice messages from the database
"""

from app.database import SessionLocal
from app.service.invoice_message_service import InvoiceMessageService

def delete_invoices(invoice_ids: list):
    """Delete invoice messages by IDs"""
    db = SessionLocal()
    try:
        invoice_service = InvoiceMessageService(db)
        
        print(f"Attempting to delete invoice messages with IDs: {invoice_ids}")
        
        # Delete multiple invoices
        result = invoice_service.delete_multiple_invoices(invoice_ids)
        
        print(f"✅ {result['message']}")
        print(f"Deleted count: {result['deleted_count']}")
        
        if result['not_found_ids']:
            print(f"❌ Not found IDs: {result['not_found_ids']}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error deleting invoices: {e}")
        return None
    finally:
        db.close()

def list_all_invoices():
    """List all invoice messages in the database"""
    db = SessionLocal()
    try:
        invoice_service = InvoiceMessageService(db)
        
        print("📋 Current invoice messages in database:")
        print("-" * 50)
        
        # Get all invoices
        all_invoices = invoice_service.repository.get_all_invoices()
        
        if not all_invoices:
            print("No invoice messages found in database.")
            return
        
        for invoice in all_invoices:
            print(f"ID: {invoice.id} | Invoice Number: {invoice.invoice_number} | Status: {invoice.status}")
        
        print("-" * 50)
        
    except Exception as e:
        print(f"❌ Error listing invoices: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    # First, list all current invoices
    print("🔍 Checking current invoice messages...")
    list_all_invoices()
    
    print("\n🗑️  Deleting invoice messages with ID 1 and ID 3...")
    
    # Delete invoices with ID 1 and ID 3
    result = delete_invoices([1, 3])
    
    if result:
        print("\n✅ Deletion completed!")
        
        # List remaining invoices
        print("\n🔍 Checking remaining invoice messages...")
        list_all_invoices()
    else:
        print("\n❌ Deletion failed!") 