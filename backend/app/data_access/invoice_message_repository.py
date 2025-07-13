# data_access/invoice_message_repository.py
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.invoice_message_model import InvoiceMessage


class InvoiceMessageRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create_invoice_message(self, paypal_invoice_id: str, invoice_number: str, 
                              invoice_data: Dict[str, Any], preview_data: Dict[str, Any], 
                              status: str = "DRAFT") -> InvoiceMessage:
        """Create a new invoice message"""
        db_invoice_message = InvoiceMessage(
            paypal_invoice_id=paypal_invoice_id,
            invoice_number=invoice_number,
            status=status,
            invoice_data=invoice_data,
            preview_data=preview_data
        )
        self.db.add(db_invoice_message)
        self.db.commit()
        self.db.refresh(db_invoice_message)
        return db_invoice_message
    
    def get_invoice_message_by_paypal_id(self, paypal_invoice_id: str) -> Optional[InvoiceMessage]:
        """Get invoice message by PayPal invoice ID"""
        return self.db.query(InvoiceMessage).filter(
            InvoiceMessage.paypal_invoice_id == paypal_invoice_id
        ).first()
    
    def get_invoice_message_by_invoice_number(self, invoice_number: str) -> Optional[InvoiceMessage]:
        """Get invoice message by invoice number"""
        return self.db.query(InvoiceMessage).filter(
            InvoiceMessage.invoice_number == invoice_number
        ).first()
    
    def get_invoices_by_status(self, statuses: List[str]) -> List[InvoiceMessage]:
        """Get invoices by status list"""
        return self.db.query(InvoiceMessage).filter(
            InvoiceMessage.status.in_(statuses)
        ).order_by(InvoiceMessage.created_at.desc()).all()
    
    def update_invoice_status(self, paypal_invoice_id: str, new_status: str) -> Optional[InvoiceMessage]:
        """Update invoice status"""
        invoice_message = self.get_invoice_message_by_paypal_id(paypal_invoice_id)
        if invoice_message:
            invoice_message.status = new_status
            self.db.commit()
            self.db.refresh(invoice_message)
        return invoice_message
    
    def get_all_invoices(self) -> List[InvoiceMessage]:
        """Get all invoice messages"""
        return self.db.query(InvoiceMessage).order_by(InvoiceMessage.created_at.desc()).all()
    
    def delete_invoice_message_by_id(self, invoice_id: int) -> bool:
        """Delete invoice message by ID"""
        invoice_message = self.db.query(InvoiceMessage).filter(
            InvoiceMessage.id == invoice_id
        ).first()
        
        if invoice_message:
            self.db.delete(invoice_message)
            self.db.commit()
            return True
        return False
    
    def delete_invoice_message_by_paypal_id(self, paypal_invoice_id: str) -> bool:
        """Delete invoice message by PayPal invoice ID"""
        invoice_message = self.get_invoice_message_by_paypal_id(paypal_invoice_id)
        
        if invoice_message:
            self.db.delete(invoice_message)
            self.db.commit()
            return True
        return False
    
    def delete_multiple_invoices_by_ids(self, invoice_ids: List[int]) -> Dict[str, Any]:
        """Delete multiple invoice messages by IDs"""
        deleted_count = 0
        not_found_ids = []
        
        for invoice_id in invoice_ids:
            invoice_message = self.db.query(InvoiceMessage).filter(
                InvoiceMessage.id == invoice_id
            ).first()
            
            if invoice_message:
                self.db.delete(invoice_message)
                deleted_count += 1
            else:
                not_found_ids.append(invoice_id)
        
        self.db.commit()
        
        return {
            "deleted_count": deleted_count,
            "not_found_ids": not_found_ids
        } 