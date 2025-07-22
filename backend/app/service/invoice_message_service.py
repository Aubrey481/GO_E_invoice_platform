# service/invoice_message_service.py
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.data_access.invoice_message_repository import InvoiceMessageRepository
from app.utils.invoice_utils import create_preview_data


class InvoiceMessageService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = InvoiceMessageRepository(db)
    
    def create_invoice_message(self, user_id: int, paypal_invoice_id: str, invoice_number: str, 
                              invoice_data: Dict[str, Any], status: str = "DRAFT") -> Dict[str, Any]:
        """Create a new invoice message with preview data"""
        # Generate preview data from invoice data
        from app.utils.invoice_utils import create_invoice_from_form_data
        invoice = create_invoice_from_form_data(invoice_data)
        preview_data = create_preview_data(invoice)
        
        # Create and store in database
        db_invoice_message = self.repository.create_invoice_message(
            user_id=user_id,
            paypal_invoice_id=paypal_invoice_id,
            invoice_number=invoice_number,
            invoice_data=invoice_data,
            preview_data=preview_data,
            status=status
        )
        
        return {
            "id": db_invoice_message.id,
            "paypal_invoice_id": db_invoice_message.paypal_invoice_id,
            "invoice_number": db_invoice_message.invoice_number,
            "status": db_invoice_message.status,
            "preview_data": db_invoice_message.preview_data,
            "created_at": db_invoice_message.created_at.isoformat() if db_invoice_message.created_at else None
        }
    
    def get_pending_invoices(self, user_id: int) -> List[Dict[str, Any]]:
        """Get invoices that are not completed (not paid, marked_as_paid, or partially_refunded)"""
        # Get all invoices and filter by status
        all_invoices = self.repository.get_all_invoices(user_id)
        completed_statuses = ["paid", "marked_as_paid", "partially_refunded"]
        
        pending_invoices = [
            invoice for invoice in all_invoices 
            if invoice.status.lower() not in completed_statuses
        ]
        
        return [
            {
                "id": invoice.id,
                "paypal_invoice_id": invoice.paypal_invoice_id,
                "invoice_number": invoice.invoice_number,
                "status": invoice.status.upper(),
                "preview_data": invoice.preview_data,
                "created_at": invoice.created_at.isoformat() if invoice.created_at else None
            }
            for invoice in pending_invoices
        ]
    
    def get_history_invoices(self, user_id: int) -> List[Dict[str, Any]]:
        """Get invoices that are completed (paid, marked_as_paid, or partially_refunded)"""
        # Get all invoices and filter by status
        all_invoices = self.repository.get_all_invoices(user_id)
        completed_statuses = ["paid", "marked_as_paid", "partially_refunded"]
        
        history_invoices = [
            invoice for invoice in all_invoices 
            if invoice.status.lower() in completed_statuses
        ]
        
        return [
            {
                "id": invoice.id,
                "paypal_invoice_id": invoice.paypal_invoice_id,
                "invoice_number": invoice.invoice_number,
                "status": invoice.status.upper(),
                "preview_data": invoice.preview_data,
                "created_at": invoice.created_at.isoformat() if invoice.created_at else None
            }
            for invoice in history_invoices
        ]
    
    def update_invoice_status(self, user_id: int, paypal_invoice_id: str, new_status: str) -> Dict[str, Any]:
        """Update invoice status"""
        invoice_message = self.repository.update_invoice_status(user_id, paypal_invoice_id, new_status)
        
        if invoice_message:
            return {
                "id": invoice_message.id,
                "paypal_invoice_id": invoice_message.paypal_invoice_id,
                "invoice_number": invoice_message.invoice_number,
                "status": invoice_message.status.upper(),
                "preview_data": invoice_message.preview_data,
                "created_at": invoice_message.created_at.isoformat() if invoice_message.created_at else None
            }
        else:
            raise ValueError(f"Invoice with PayPal ID {paypal_invoice_id} not found")

    def refresh_invoices(self, user_id: int) -> Dict[str, Any]:
        """
        Refresh invoice statuses from PayPal API and return updated unfinished invoices
        
        Returns:
            Dict containing:
            - updated_count: Number of invoices updated
            - unfinished_invoices: List of unfinished invoices (not completed)
            - completed_invoices: List of newly completed invoices (paid, marked_as_paid, partially_refunded)
        """
        from app.service.invoice_service import PayPalAPI
        
        # Get all invoices from database
        all_invoices = self.repository.get_all_invoices(user_id)
        
        updated_count = 0
        completed_invoices = []
        unfinished_invoices = []
        
        # Define completed statuses
        completed_statuses = ["paid", "marked_as_paid", "partially_refunded"]
        
        for invoice in all_invoices:
            try:
                # Get current status from PayPal
                paypal_status = PayPalAPI.get_invoice_status(invoice.paypal_invoice_id)
                paypal_status_lower = paypal_status.lower()

                # If invoice is already completed, do not update its status
                if invoice.status.lower() in completed_statuses:
                    # Add to completed_invoices if not already present
                    completed_invoices.append({
                        "id": invoice.id,
                        "paypal_invoice_id": invoice.paypal_invoice_id,
                        "invoice_number": invoice.invoice_number,
                        "old_status": invoice.status.upper(),
                        "new_status": invoice.status.upper(),
                        "preview_data": invoice.preview_data,
                        "created_at": invoice.created_at.isoformat() if invoice.created_at else None
                    })
                    continue

                # Update if status has changed and not completed
                if paypal_status_lower != invoice.status.lower():
                    self.repository.update_invoice_status(user_id, invoice.paypal_invoice_id, paypal_status_lower)
                    updated_count += 1

                    # Check if invoice was just completed
                    if paypal_status_lower in completed_statuses and invoice.status.lower() not in completed_statuses:
                        completed_invoices.append({
                            "id": invoice.id,
                            "paypal_invoice_id": invoice.paypal_invoice_id,
                            "invoice_number": invoice.invoice_number,
                            "old_status": invoice.status.upper(),
                            "new_status": paypal_status_lower.upper(),
                            "preview_data": invoice.preview_data,
                            "created_at": invoice.created_at.isoformat() if invoice.created_at else None
                        })

                # Add to appropriate list based on current status
                if paypal_status_lower not in completed_statuses:
                    unfinished_invoices.append({
                        "id": invoice.id,
                        "paypal_invoice_id": invoice.paypal_invoice_id,
                        "invoice_number": invoice.invoice_number,
                        "status": paypal_status_lower.upper(),
                        "preview_data": invoice.preview_data,
                        "created_at": invoice.created_at.isoformat() if invoice.created_at else None
                    })

            except Exception as e:
                print(f"Error refreshing invoice {invoice.paypal_invoice_id}: {e}")
                # If we can't get status from PayPal, keep current status
                if invoice.status.lower() not in completed_statuses:
                    unfinished_invoices.append({
                        "id": invoice.id,
                        "paypal_invoice_id": invoice.paypal_invoice_id,
                        "invoice_number": invoice.invoice_number,
                        "status": invoice.status.upper(),
                        "preview_data": invoice.preview_data,
                        "created_at": invoice.created_at.isoformat() if invoice.created_at else None
                    })
        
        return {
            "updated_count": updated_count,
            "unfinished_invoices": unfinished_invoices,
            "completed_invoices": completed_invoices
        }

    def delete_invoice_message(self, user_id: int, invoice_id: int) -> Dict[str, Any]:
        """Delete invoice message by ID"""
        success = self.repository.delete_invoice_message_by_id(user_id, invoice_id)
        if success:
            return {
                "success": True,
                "message": f"Invoice message with ID {invoice_id} deleted successfully"
            }
        else:
            raise ValueError(f"Invoice message with ID {invoice_id} not found")
    
    def delete_invoice_message_by_paypal_id(self, user_id: int, paypal_invoice_id: str) -> Dict[str, Any]:
        """Delete invoice message by PayPal invoice ID"""
        success = self.repository.delete_invoice_message_by_paypal_id(user_id, paypal_invoice_id)
        if success:
            return {
                "success": True,
                "message": f"Invoice message with PayPal ID {paypal_invoice_id} deleted successfully"
            }
        else:
            raise ValueError(f"Invoice message with PayPal ID {paypal_invoice_id} not found")
    
    def delete_multiple_invoices(self, user_id: int, invoice_ids: List[int]) -> Dict[str, Any]:
        """Delete multiple invoice messages by IDs"""
        result = self.repository.delete_multiple_invoices_by_ids(user_id, invoice_ids)
        return {
            "success": True,
            "message": f"Deleted {result['deleted_count']} invoice messages",
            "deleted_count": result["deleted_count"],
            "not_found_ids": result["not_found_ids"]
        }

    def send_invoice(self, user_id: int, paypal_invoice_id: str, send_to_recipient: bool = True, send_to_invoicer: bool = False) -> Dict[str, Any]:
        """
        Send invoice to recipients and update database status
        
        Args:
            user_id: ID of the user
            paypal_invoice_id: PayPal invoice ID
            send_to_recipient: Whether to send to the recipient (customer)
            send_to_invoicer: Whether to send to the invoicer (supplier)
            
        Returns:
            Dict: Send result with updated invoice data
        """
        from app.service.invoice_service import InvoiceService
        
        # Send invoice via PayPal API
        send_result = InvoiceService.send_invoice(paypal_invoice_id, send_to_recipient, send_to_invoicer)
        
        # Update status in database to SENT
        # The send_result should contain "SENT" status after successful send
        updated_invoice = self.update_invoice_status(user_id, paypal_invoice_id, send_result["status"])
        
        return {
            "success": True,
            "message": "Invoice sent successfully",
            "invoice_id": paypal_invoice_id,
            "status": send_result["status"],
            "send_to_recipient": send_to_recipient,
            "send_to_invoicer": send_to_invoicer,
            "invoice_data": updated_invoice
        }

    def get_invoice_message_by_invoice_number(self, user_id: int, invoice_number: str) -> Dict[str, Any]:
        """Get invoice message by invoice number for a user"""
        invoice = self.repository.get_invoice_message_by_invoice_number(user_id, invoice_number)
        if not invoice:
            raise ValueError(f"Invoice with number {invoice_number} not found for user {user_id}")
        return {
            "id": invoice.id,
            "paypal_invoice_id": invoice.paypal_invoice_id,
            "invoice_number": invoice.invoice_number,
            "status": invoice.status.upper(),
            "invoice_data": invoice.invoice_data,
            "preview_data": invoice.preview_data,
            "created_at": invoice.created_at.isoformat() if invoice.created_at else None
        }

 