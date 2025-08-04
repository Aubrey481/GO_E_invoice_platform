import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, Any, Optional

class EmailService:
    """Email service for sending payment confirmation notifications"""
    
    def __init__(self):
        self.setup_logging()
        self.setup_email_config()
        
    def setup_logging(self):
        """Setup logging for email notifications"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('email_notifications.log'),
                logging.StreamHandler()
            ]
        )
        
    def setup_email_config(self):
        """Setup email configuration from environment variables"""
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_username = os.getenv('EMAIL_USERNAME')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        
    def send_payment_confirmation_email(self, user_name: str, user_email: str, invoice_data: Dict[str, Any]) -> bool:
        """
        Send payment confirmation email to user
        
        Args:
            user_name: Name of the user
            user_email: Email address to send to
            invoice_data: Invoice data containing payment information
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        import uuid
        email_id = str(uuid.uuid4())[:8]  # Generate unique ID for tracking
        
        try:
            logging.info(f"🔄 [EMAIL-{email_id}] Starting payment confirmation email send")
            # Reload email configuration in case environment variables were loaded after service initialization
            self.setup_email_config()
            
            # Extract invoice information
            invoice_number = invoice_data.get('invoice_number', 'Unknown')
            customer_name = invoice_data.get('customer_name', 'Customer')
            total_amount = invoice_data.get('total_amount', '0.00')
            paid_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"Go E-invoice <{self.email_username}>" if self.email_username else 'Go E-invoice <noreply@go-einvoice.com>'
            msg['To'] = user_email
            msg['Subject'] = 'Your invoice has been paid – Confirmation'
            
            # Email body - exact format as requested
            body = f"""Hello {user_name},

We're writing to let you know that one of your invoices has been marked as PAID.

Invoice Summary:
Invoice number: {invoice_number}
Customer: {customer_name}
Amount Paid: ${total_amount} AUD
Paid On: {paid_time}

You can view or download this invoice from your history page.

Thank you for using Go E-invoice
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email if SMTP credentials are configured
            if self.email_username and self.email_password:
                try:
                    with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                        server.starttls()
                        server.login(self.email_username, self.email_password)
                        server.send_message(msg)
                    logging.info(f"📧 [EMAIL-{email_id}] PAYMENT CONFIRMATION EMAIL SENT:")
                    logging.info(f"   To: {user_email}")
                    logging.info(f"   Subject: Your invoice has been paid – Confirmation")
                    logging.info(f"   Invoice: {invoice_number}")
                    logging.info(f"   Amount: ${total_amount} AUD")
                    logging.info(f"   Customer: {customer_name}")
                    logging.info("-" * 50)
                except smtplib.SMTPAuthenticationError as e:
                    logging.error(f"❌ SMTP Authentication failed: {e}")
                    logging.error(f"   Please check your email credentials in .env file")
                    return False
                except smtplib.SMTPConnectError as e:
                    logging.error(f"❌ SMTP Connection failed: {e}")
                    logging.error(f"   Please check your SMTP server and port settings")
                    return False
                except Exception as e:
                    logging.error(f"❌ SMTP Error: {e}")
                    return False
            else:
                # Log email content for development/demo purposes
                logging.info(f"📧 [EMAIL-{email_id}] PAYMENT CONFIRMATION EMAIL (DEMO MODE):")
                logging.info(f"   To: {user_email}")
                logging.info(f"   Subject: Your invoice has been paid – Confirmation")
                logging.info(f"   Invoice: {invoice_number}")
                logging.info(f"   Amount: ${total_amount} AUD")
                logging.info(f"   Customer: {customer_name}")
                logging.info(f"   Body:")
                logging.info(body)
                logging.info("-" * 50)
            
            logging.info(f"✅ [EMAIL-{email_id}] Payment confirmation email completed successfully")
            return True
            
        except Exception as e:
            logging.error(f"❌ [EMAIL-{email_id}] Failed to send payment confirmation email: {e}")
            return False
    
    def send_test_email(self, user_email: str, test_data: Dict[str, Any]) -> bool:
        """Send a test email for verification purposes"""
        try:
            # Reload email configuration in case environment variables were loaded after service initialization
            self.setup_email_config()
            
            msg = MIMEMultipart()
            msg['From'] = f"Go E-invoice <{self.email_username}>" if self.email_username else 'Go E-invoice <noreply@go-einvoice.com>'
            msg['To'] = user_email
            msg['Subject'] = 'Test Email - Go E-invoice'
            
            body = f"""Hello,

This is a test email from Go E-invoice system.

Test Data:
- Invoice: {test_data.get('invoice_number', 'TEST-001')}
- Amount: {test_data.get('amount', '$100.00')}
- Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This email confirms that the notification system is working correctly.

Best regards,
Go E-invoice Team
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            if self.email_username and self.email_password:
                with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.email_username, self.email_password)
                    server.send_message(msg)
                logging.info(f"📧 TEST EMAIL SENT to {user_email}")
            else:
                logging.info(f"📧 TEST EMAIL (DEMO MODE) to {user_email}")
                logging.info(f"   Body: {body}")
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to send test email: {e}")
            return False
    
    def send_reminder_email(self, customer_email: str, reminder_data: Dict[str, Any], custom_content: Dict[str, Any] = None, custom_email: str = None) -> bool:
        """
        Send reminder email to customer
        
        Args:
            customer_email: Customer's email address (from database)
            reminder_data: Invoice and customer data
            custom_content: Optional custom email content
            custom_email: Optional custom email address to override customer_email
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Reload email configuration in case environment variables were loaded after service initialization
            self.setup_email_config()
            # Extract invoice information
            invoice_number = reminder_data.get('invoice_number', 'Unknown')
            customer_name = reminder_data.get('customer_name', 'Customer')
            sender_name = reminder_data.get('sender_name', 'Your Company')
            total_amount = reminder_data.get('total_amount', '0.00')
            
            # Use custom content if provided, otherwise use default
            if custom_content:
                subject = custom_content.get('subject', f'Friendly Reminder: Payment Due for Invoice #{invoice_number}')
                body = custom_content.get('body', '')
            else:
                # Default email content
                subject = f'Friendly Reminder: Payment Due for Invoice #{invoice_number}'
                body = f"""Hi {customer_name},

We hope you're doing well!

This is a gentle reminder that payment for the following invoice is still pending:

Invoice Details:
Invoice Number: {invoice_number}
Issued By: {sender_name}
Amount: ${total_amount} AUD

Please process the payment at your earliest convenience.

Thank you for your business!

Best regards,
{sender_name}
"""
            
            # Use custom email if provided, otherwise use customer email from database
            email_to_send = custom_email or customer_email
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = f"Go E-invoice <{self.email_username}>" if self.email_username else 'Go E-invoice <noreply@go-einvoice.com>'
            msg['To'] = email_to_send
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email if SMTP credentials are configured
            if self.email_username and self.email_password:
                with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.email_username, self.email_password)
                    server.send_message(msg)
                logging.info(f"📧 REMINDER EMAIL SENT:")
                logging.info(f"   To: {email_to_send}")
                if custom_email:
                    logging.info(f"   Original Email: {customer_email}")
                    logging.info(f"   Custom Email: {custom_email}")
                logging.info(f"   Subject: {subject}")
                logging.info(f"   Invoice: {invoice_number}")
                logging.info(f"   Customer: {customer_name}")
                logging.info(f"   Amount: ${total_amount} AUD")
                logging.info("-" * 50)
            else:
                # Log email content for development/demo purposes
                logging.info(f"📧 REMINDER EMAIL (DEMO MODE):")
                logging.info(f"   To: {email_to_send}")
                if custom_email:
                    logging.info(f"   Original Email: {customer_email}")
                    logging.info(f"   Custom Email: {custom_email}")
                logging.info(f"   Subject: {subject}")
                logging.info(f"   Invoice: {invoice_number}")
                logging.info(f"   Customer: {customer_name}")
                logging.info(f"   Amount: ${total_amount} AUD")
                logging.info(f"   Body:")
                logging.info(body)
                logging.info("-" * 50)
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to send reminder email: {e}")
            return False

# Create global email service instance
email_service = EmailService() 