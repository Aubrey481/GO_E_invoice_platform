from flask import Blueprint, request, jsonify, send_file, g
from pydantic import ValidationError
from app.service.invoice_service import InvoiceService
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data
from app.database import SessionLocal
from app.service.invoice_message_service import InvoiceMessageService
from app.service.auto_refresh_service import auto_refresh_service
from app.service.email_service import email_service
from io import BytesIO
from app.security.jwt_utils import token_required


invoice_bp = Blueprint('invoice', __name__)


@invoice_bp.route('/generate', methods=['POST'])
@token_required
def create_draft_invoice():
    """Create a draft invoice in PayPal and store in database"""
    db = SessionLocal()
    try:
        user_id = g.user_id
        data = request.get_json()
        
        # Create draft invoice using the service with storage
        draft_result = InvoiceService.create_draft_invoice_with_storage(data, db, user_id=user_id)
        
        return jsonify({
            'success': True,
            'message': 'Draft invoice created successfully',
            'data': draft_result
        })
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/export', methods=['POST'])
@token_required
def export_invoice():
    """Export invoice in PDF or XML format by invoice number"""
    db = SessionLocal()
    try:
        user_id = g.user_id
        data = request.get_json()
        invoice_number = data.get('invoiceNumber')
        format_type = data.get('format', 'pdf')  # Default to PDF
        
        if not invoice_number:
            return jsonify({'error': 'Missing invoice number'}), 400
        if format_type not in ['pdf', 'xml']:
            return jsonify({'error': 'Invalid format. Use "pdf" or "xml"'}), 400
        
        # Fetch invoice data from DB
        invoice_message_service = InvoiceMessageService(db)
        invoice_message = invoice_message_service.get_invoice_message_by_invoice_number(user_id, invoice_number)
        invoice_data = invoice_message['invoice_data']
        invoice_data['paypal_invoice_id'] = invoice_message.get('paypal_invoice_id', '')
        invoice_data['invoiceNumber'] = invoice_message.get('invoice_number', '')
        invoice_data['issueDate'] = invoice_data.get('issueDate') or invoice_message.get('created_at', '')
        invoice_content = InvoiceService.export_from_form_data(invoice_data, format_type)
        
        # Prepare file response
        file_buffer = BytesIO(invoice_content)
        file_buffer.seek(0)
        
        # Set appropriate filename and content type
        if format_type == 'pdf':
            filename = f"invoice_{invoice_number}.pdf"
            mimetype = 'application/pdf'
        else:
            filename = f"invoice_{invoice_number}.xml"
            mimetype = 'application/xml'
        
        return send_file(
            file_buffer,
            as_attachment=True,
            download_name=filename,
            mimetype=mimetype
        )
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/preview', methods=['POST'])
@token_required
def preview_invoice():
    """Preview invoice data by invoice number (fetch from DB)"""
    db = SessionLocal()
    try:
        user_id = g.user_id
        data = request.get_json()
        invoice_number = data.get('invoiceNumber')
        if not invoice_number:
            return jsonify({'error': 'Missing invoice number'}), 400

        invoice_message_service = InvoiceMessageService(db)
        invoice_message = invoice_message_service.get_invoice_message_by_invoice_number(user_id, invoice_number)
        invoice_data = invoice_message['invoice_data']
        
        # Create invoice model (Pydantic will handle validation)
        invoice = create_invoice_from_form_data(invoice_data)
        
        # Prepare preview data using utility function
        preview_data = create_preview_data(invoice)
        
        return jsonify({'preview': preview_data})
        
    except ValidationError as e:
        return jsonify({'error': f'Invalid invoice data: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/validate', methods=['POST'])
def validate_invoice():
    """Validate invoice data without generating"""
    try:
        data = request.get_json()
        
        # Create invoice model (Pydantic will handle validation)
        invoice = create_invoice_from_form_data(data)
        
        return jsonify({
            'valid': True,
            'errors': []
        })
        
    except ValidationError as e:
        error_messages = []
        for error in e.errors():
            field = ' -> '.join(str(x) for x in error['loc'])
            message = error['msg']
            error_messages.append(f"{field}: {message}")
        
        return jsonify({
            'valid': False,
            'errors': error_messages
        })
    except ValueError as e:
        # Handle specific validation errors from create_invoice_from_form_data
        return jsonify({
            'valid': False,
            'errors': [str(e)]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/pending', methods=['GET'])
@token_required
def get_pending_invoices():
    """Get pending invoices (DRAFT and SENT status)"""
    db = SessionLocal()
    try:
        user_id = g.user_id
        invoice_message_service = InvoiceMessageService(db)
        pending_invoices = invoice_message_service.get_pending_invoices(user_id=user_id)
        
        return jsonify({
            'success': True,
            'data': pending_invoices
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/history', methods=['GET'])
@token_required
def get_history_invoices():
    """Get history invoices (PAID and MARKED_AS_PAID status)"""
    db = SessionLocal()
    try:
        user_id = g.user_id
        invoice_message_service = InvoiceMessageService(db)
        history_invoices = invoice_message_service.get_history_invoices(user_id=user_id)
        
        return jsonify({
            'success': True,
            'data': history_invoices
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/status/<paypal_invoice_id>', methods=['PUT'])
@token_required
def update_invoice_status(paypal_invoice_id):
    db = SessionLocal()
    try:
        user_id = g.user_id
        data = request.get_json()
        new_status = data.get('status')
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        
        # Convert to uppercase for validation and storage
        new_status_upper = new_status.upper()
        valid_statuses = ["DRAFT", "SENT", "PAID", "MARKED_AS_PAID"]
        if new_status_upper not in valid_statuses:
            return jsonify({'error': f'Invalid status. Must be one of: {valid_statuses}'}), 400
        
        invoice_message_service = InvoiceMessageService(db)
        updated_invoice = invoice_message_service.update_invoice_status(user_id, paypal_invoice_id, new_status_upper)
        return jsonify({
            'success': True,
            'message': f'Invoice status updated to {new_status_upper}',
            'data': updated_invoice
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/refresh', methods=['GET'])
@token_required
def refresh_invoices():
    """Refresh invoice statuses from PayPal API and return updated unfinished invoices"""
    db = SessionLocal()
    try:
        user_id = g.user_id
        invoice_message_service = InvoiceMessageService(db)
        refresh_result = invoice_message_service.refresh_invoices(user_id=user_id)
        
        # Also return current pending and history invoices for immediate frontend update
        pending_invoices = invoice_message_service.get_pending_invoices(user_id=user_id)
        history_invoices = invoice_message_service.get_history_invoices(user_id=user_id)
        
        return jsonify({
            'success': True,
            'message': f'Refreshed {refresh_result["updated_count"]} invoices',
            'data': refresh_result,
            'pending_invoices': pending_invoices,
            'history_invoices': history_invoices
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/send/<paypal_invoice_id>', methods=['POST'])
@token_required
def send_invoice(paypal_invoice_id):
    db = SessionLocal()
    try:
        user_id = g.user_id
        data = request.get_json() or {}
        send_to_recipient = data.get('send_to_recipient', True)
        send_to_invoicer = data.get('send_to_invoicer', False)
        invoice_message_service = InvoiceMessageService(db)
        send_result = invoice_message_service.send_invoice(
            user_id,
            paypal_invoice_id, 
            send_to_recipient, 
            send_to_invoicer
        )
        return jsonify({
            'success': True,
            'message': 'Invoice sent successfully',
            'data': send_result
        })
    except ValueError as e:
        error_msg = str(e)
        print(f"Send invoice ValueError: {error_msg}")
        return jsonify({'error': error_msg}), 404
    except Exception as e:
        error_msg = str(e)
        print(f"Send invoice Exception: {error_msg}")
        return jsonify({'error': error_msg}), 500
    finally:
        db.close()


# Auto-refresh and notification routes
@invoice_bp.route('/auto-refresh/start', methods=['POST'])
@token_required
def start_auto_refresh():
    """Start automated refresh process"""
    try:
        data = request.get_json() or {}
        interval = data.get('interval', 300)  # Default 5 minutes
        result = auto_refresh_service.start_auto_refresh()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/auto-refresh/stop', methods=['POST'])
@token_required
def stop_auto_refresh():
    """Stop automated refresh process"""
    try:
        result = auto_refresh_service.stop_auto_refresh()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/auto-refresh/status', methods=['GET'])
@token_required
def get_auto_refresh_status():
    """Get current auto-refresh status"""
    try:
        status = auto_refresh_service.get_status()
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/auto-refresh/interval', methods=['PUT'])
@token_required
def update_auto_refresh_interval():
    """Update auto-refresh interval"""
    try:
        data = request.get_json() or {}
        interval = data.get('interval', 300)
        result = auto_refresh_service.set_interval(interval)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/test-email', methods=['POST'])
@token_required
def test_email():
    """Send a test email notification"""
    try:
        user_id = g.user_id
        data = request.get_json() or {}
        notification_email = data.get('notification_email')
        
        if not notification_email:
            return jsonify({'error': 'Notification email is required'}), 400
        
        # Get user info
        from app.data_access.user_repository import UserRepository
        repo = UserRepository()
        user = repo.find_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Send test email
        test_data = {
            'invoice_number': 'TEST-001',
            'amount': '$100.00'
        }
        
        success = email_service.send_test_email(notification_email, test_data)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Test email sent successfully (check backend console for details)',
                'data': {
                    'notification_email': notification_email,
                    'user_name': user.username
                }
            })
        else:
            return jsonify({'error': 'Failed to send test email'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/send-reminder/<invoice_number>', methods=['POST'])
@token_required
def send_reminder_email(invoice_number):
    """Send reminder email to customer for a specific invoice"""
    try:
        user_id = g.user_id
        data = request.get_json() or {}
        
        # Get custom email content if provided
        custom_content = None
        if data.get('custom_content'):
            custom_content = {
                'subject': data['custom_content'].get('subject'),
                'body': data['custom_content'].get('body')
            }
        
        # Get custom email address if provided
        custom_email = data.get('custom_email')
        
        # Validate custom email if provided
        if custom_email:
            import re
            email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
            if not re.match(email_regex, custom_email):
                return jsonify({'error': 'Invalid custom email format'}), 400
        
        # Get invoice details for reminder
        db = SessionLocal()
        try:
            invoice_message_service = InvoiceMessageService(db)
            reminder_data = invoice_message_service.get_invoice_for_reminder(user_id, invoice_number)
            
            # Send reminder email
            success = email_service.send_reminder_email(
                customer_email=reminder_data['customer_email'],
                reminder_data=reminder_data,
                custom_content=custom_content,
                custom_email=custom_email
            )
            
            # Determine which email was used for the message
            email_used = custom_email or reminder_data['customer_email']
            
            if success:
                return jsonify({
                    'success': True,
                    'message': f'Reminder email sent successfully to {email_used}',
                    'data': {
                        'invoice_number': invoice_number,
                        'original_customer_email': reminder_data['customer_email'],
                        'email_used': email_used,
                        'customer_name': reminder_data['customer_name'],
                        'amount': reminder_data['total_amount'],
                        'custom_email_used': custom_email is not None
                    }
                })
            else:
                return jsonify({'error': 'Failed to send reminder email'}), 500
                
        finally:
            db.close()
            
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/get-reminder-data/<invoice_number>', methods=['GET'])
@token_required
def get_reminder_data(invoice_number):
    """Get invoice data for reminder email (for frontend to populate form)"""
    try:
        user_id = g.user_id
        
        db = SessionLocal()
        try:
            invoice_message_service = InvoiceMessageService(db)
            reminder_data = invoice_message_service.get_invoice_for_reminder(user_id, invoice_number)
            
            # Provide default email template
            default_template = {
                'subject': f'Friendly Reminder: Payment Due for Invoice #{invoice_number}',
                'body': f"""Hi {reminder_data['customer_name']},

We hope you're doing well!

This is a gentle reminder that payment for the following invoice is still pending:

Invoice Details:
Invoice Number: {invoice_number}
Issued By: {reminder_data['sender_name']}
Amount: ${reminder_data['total_amount']} AUD

Please process the payment at your earliest convenience.

Thank you for your business!

Best regards,
{reminder_data['sender_name']}"""
            }
            
            return jsonify({
                'success': True,
                'data': {
                    'invoice_number': invoice_number,
                    'customer_email': reminder_data['customer_email'],
                    'customer_name': reminder_data['customer_name'],
                    'sender_name': reminder_data['sender_name'],
                    'total_amount': reminder_data['total_amount'],
                    'status': reminder_data['status'],
                    'default_template': default_template
                }
            })
            
        finally:
            db.close()
            
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500