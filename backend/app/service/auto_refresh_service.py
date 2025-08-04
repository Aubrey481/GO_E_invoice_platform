import threading
import time
import logging
from datetime import datetime
from typing import Dict, Any, List
from app.database import SessionLocal
from app.service.invoice_message_service import InvoiceMessageService
from app.service.email_service import email_service
from app.data_access.user_repository import UserRepository

class AutoRefreshService:
    """Service for automatic invoice refresh and email notifications"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(AutoRefreshService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        # Only initialize once
        if hasattr(self, 'initialized'):
            return
            
        import uuid
        self.service_id = str(uuid.uuid4())[:8]  # Generate unique ID for this service instance
        self.is_running = False
        self.refresh_thread = None
        self.refresh_interval = 300  # 5 minutes in seconds
        self.last_refresh_time = None
        self.refresh_count = 0
        self.notifications_sent = 0
        self.setup_logging()
        self.initialized = True
        logging.info(f"🔄 [SERVICE-{self.service_id}] Auto-refresh service initialized (SINGLETON)")
        
    def setup_logging(self):
        """Setup logging for auto-refresh service"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('auto_refresh.log'),
                logging.StreamHandler()
            ]
        )
        
    def start_auto_refresh(self) -> Dict[str, Any]:
        """Start the automatic refresh process"""
        if self.is_running:
            logging.warning(f"⚠️ [SERVICE-{self.service_id}] Auto-refresh already running, ignoring start request")
            return {
                "success": False, 
                "message": "Auto-refresh is already running", 
                "status": "already_running"
            }
        
        self.is_running = True
        self.refresh_thread = threading.Thread(target=self._refresh_loop, daemon=True)
        self.refresh_thread.start()
        
        logging.info(f"🔄 [SERVICE-{self.service_id}] Auto-refresh started with {self.refresh_interval}s interval")
        return {
            "success": True, 
            "message": f"Auto-refresh started with {self.refresh_interval}s interval", 
            "status": "started",
            "interval": self.refresh_interval
        }
    
    def stop_auto_refresh(self) -> Dict[str, Any]:
        """Stop the automatic refresh process"""
        if not self.is_running:
            return {
                "success": False, 
                "message": "Auto-refresh is not running", 
                "status": "not_running"
            }
        
        self.is_running = False
        if self.refresh_thread:
            self.refresh_thread.join(timeout=5)
        
        logging.info(f"🛑 [SERVICE-{self.service_id}] Auto-refresh stopped")
        return {
            "success": True, 
            "message": "Auto-refresh stopped", 
            "status": "stopped",
            "stats": self.get_stats()
        }
    
    def _refresh_loop(self):
        """Main refresh loop that runs in background thread"""
        while self.is_running:
            try:
                self._perform_refresh()
                time.sleep(self.refresh_interval)
            except Exception as e:
                logging.error(f"Error in auto-refresh loop: {e}")
                time.sleep(self.refresh_interval)
    
    def _perform_refresh(self):
        """Perform one refresh cycle - check SENT invoices and send notifications for paid invoices"""
        db = SessionLocal()
        try:
            from app.models.user_model import User
            users = db.query(User).all()
            total_updated = 0
            total_notifications = 0
            
            for user in users:
                try:
                    # Refresh SENT invoices for this user
                    invoice_service = InvoiceMessageService(db)
                    refresh_result = invoice_service.refresh_invoices(user_id=user.id)
                    total_updated += refresh_result.get('updated_count', 0)
                    
                    # Check for newly paid invoices and send notifications
                    notifications_sent = self._check_and_send_notifications(user, refresh_result, db)
                    total_notifications += notifications_sent
                    
                except Exception as e:
                    logging.error(f"Error refreshing invoices for user {user.id}: {e}")
            
            self.refresh_count += 1
            self.notifications_sent += total_notifications
            self.last_refresh_time = datetime.now()
            
            if total_updated > 0 or total_notifications > 0:
                logging.info(f"✅ [SERVICE-{self.service_id}] Auto-refresh cycle #{self.refresh_count}: Updated {total_updated} invoices, sent {total_notifications} notifications")
            else:
                logging.info(f"⏰ [SERVICE-{self.service_id}] Auto-refresh cycle #{self.refresh_count}: No updates found")
                
        except Exception as e:
            logging.error(f"Error in auto-refresh: {e}")
        finally:
            db.close()
    
    def _check_and_send_notifications(self, user, refresh_result: Dict[str, Any], db) -> int:
        """Check for newly paid invoices and send email notifications"""
        notifications_sent = 0
        completed_invoices = refresh_result.get('completed_invoices', [])
        
        for invoice in completed_invoices:
            # Check if this is a newly paid invoice
            if invoice.get('new_status') in ['PAID', 'MARKED_AS_PAID']:
                # Get user's notification email
                notification_email = user.notification_email or user.email
                
                # Prepare invoice data for email
                invoice_data = {
                    'invoice_number': invoice.get('invoice_number'),
                    'customer_name': self._extract_customer_name(invoice.get('preview_data', {})),
                    'total_amount': self._extract_total_amount(invoice.get('preview_data', {}))
                }
                
                # Send payment confirmation email
                logging.info(f"🔄 Attempting to send payment notification for invoice {invoice.get('invoice_number')} to {notification_email}")
                if email_service.send_payment_confirmation_email(
                    user_name=user.username,
                    user_email=notification_email,
                    invoice_data=invoice_data
                ):
                    # Mark this invoice as having notification sent
                    invoice_service = InvoiceMessageService(db)
                    invoice_service.mark_payment_notification_sent(invoice.get('id'))
                    notifications_sent += 1
                    logging.info(f"📧 Payment notification sent to {notification_email} for invoice {invoice.get('invoice_number')}")
                else:
                    logging.error(f"❌ Failed to send payment notification for invoice {invoice.get('invoice_number')}")
        
        return notifications_sent
    
    def _extract_customer_name(self, preview_data: Dict[str, Any]) -> str:
        """Extract customer name from preview data"""
        if not preview_data:
            return "Customer"
        
        customer = preview_data.get('customer', {})
        if isinstance(customer, dict):
            return customer.get('name', 'Customer')
        elif isinstance(customer, str):
            return customer
        else:
            return "Customer"
    
    def _extract_total_amount(self, preview_data: Dict[str, Any]) -> str:
        """Extract total amount from preview data"""
        if not preview_data:
            return "0.00"
        
        total = preview_data.get('total', 0)
        if isinstance(total, (int, float)):
            return f"{total:.2f}"
        else:
            return str(total)
    
    def _check_paid_invoices_for_notifications(self, user, db) -> int:
        """Check for paid invoices that haven't had notifications sent yet"""
        notifications_sent = 0
        
        try:
            # Get paid invoices for this user
            invoice_service = InvoiceMessageService(db)
            paid_invoices = invoice_service.get_history_invoices(user.id)
            
            # Filter for PAID and MARKED_AS_PAID invoices
            paid_invoices = [inv for inv in paid_invoices if inv.get('status') in ['PAID', 'MARKED_AS_PAID']]
            
            logging.info(f"🔍 Checking {len(paid_invoices)} paid invoices for user {user.id}")
            
            for invoice in paid_invoices:
                # Check if this invoice has already had a notification sent
                if invoice.get('payment_notification_sent'):
                    logging.debug(f"⏭️ Skipping invoice {invoice.get('invoice_number')} - notification already sent")
                    continue
                
                # Get user's notification email
                notification_email = user.notification_email or user.email
                
                # Prepare invoice data for email
                invoice_data = {
                    'invoice_number': invoice.get('invoice_number'),
                    'customer_name': self._extract_customer_name(invoice.get('preview_data', {})),
                    'total_amount': self._extract_total_amount(invoice.get('preview_data', {}))
                }
                
                # Send payment confirmation email
                if email_service.send_payment_confirmation_email(
                    user_name=user.username,
                    user_email=notification_email,
                    invoice_data=invoice_data
                ):
                    # Mark this invoice as having notification sent
                    invoice_service.mark_payment_notification_sent(invoice.get('id'))
                    notifications_sent += 1
                    logging.info(f"📧 Payment notification sent to {notification_email} for invoice {invoice.get('invoice_number')}")
            
            if notifications_sent > 0:
                logging.info(f"✅ Sent {notifications_sent} payment notifications for user {user.id}")
            
        except Exception as e:
            logging.error(f"Error checking paid invoices for notifications for user {user.id}: {e}")
        
        return notifications_sent
    
    def get_status(self) -> Dict[str, Any]:
        """Get current auto-refresh status"""
        return {
            "is_running": self.is_running,
            "interval_seconds": self.refresh_interval,
            "last_refresh_time": self.last_refresh_time.isoformat() if self.last_refresh_time else None,
            "refresh_count": self.refresh_count,
            "notifications_sent": self.notifications_sent,
            "stats": self.get_stats()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get auto-refresh statistics"""
        uptime_seconds = 0
        if self.last_refresh_time:
            uptime_seconds = (datetime.now() - self.last_refresh_time).total_seconds()
        
        return {
            "total_refresh_cycles": self.refresh_count,
            "total_notifications_sent": self.notifications_sent,
            "last_refresh_time": self.last_refresh_time.isoformat() if self.last_refresh_time else None,
            "uptime_seconds": uptime_seconds
        }
    
    def set_interval(self, interval_seconds: int) -> Dict[str, Any]:
        """Update refresh interval"""
        if interval_seconds < 60:  # Minimum 1 minute
            return {
                "success": False, 
                "message": "Interval must be at least 60 seconds", 
                "status": "invalid_interval"
            }
        
        self.refresh_interval = interval_seconds
        return {
            "success": True, 
            "message": f"Refresh interval updated to {interval_seconds} seconds", 
            "status": "interval_updated",
            "new_interval": interval_seconds
        }

# Create global auto-refresh service instance
auto_refresh_service = AutoRefreshService() 