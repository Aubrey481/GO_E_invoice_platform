from flask import Blueprint, request, jsonify, send_file, g
from pydantic import ValidationError
from app.service.invoice_service import InvoiceService
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data
from app.database import get_current_session
from app.service.invoice_message_service import InvoiceMessageService
from app.service.auto_refresh_service import auto_refresh_service
from app.service.email_service import email_service
from io import BytesIO
from app.utils.jwt_utils import token_required
from datetime import datetime
from app.data_access.user_repository import UserRepository


invoice_bp = Blueprint('invoice', __name__)


@invoice_bp.route('/generate', methods=['POST'])
@token_required
def create_draft_invoice():
    """Create a draft invoice in PayPal and store in database"""
    db = get_current_session()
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
    db = get_current_session()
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
        
        if not invoice_message:
            return jsonify({'error': 'Invoice not found'}), 404
            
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
    """Preview invoice data without creating in PayPal"""
    try:
        if not request.json:
            return jsonify({'error': 'Request data is required'}), 400
            
        data = request.json
        invoice_number = data.get('invoiceNumber')
        
        if not invoice_number:
            return jsonify({'error': 'Invoice number is required'}), 400
            
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Get invoice message service
        invoice_message_service = InvoiceMessageService(get_current_session())
        
        # Get invoice message by invoice number
        invoice_message = invoice_message_service.get_invoice_message_by_invoice_number(user_id, invoice_number)
        
        if not invoice_message:
            return jsonify({'error': 'Invoice not found'}), 404
            
        return jsonify({
            'success': True,
            'preview': invoice_message['preview_data']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/validate', methods=['POST'])
@token_required
def validate_invoice():
    """Validate invoice data without creating in PayPal"""
    try:
        if not request.json:
            return jsonify({'error': 'Request data is required'}), 400
            
        data = request.json
        
        # Validate invoice data using invoice utils
        try:
            invoice = create_invoice_from_form_data(data)
            return jsonify({
                'valid': True,
                'errors': []
            })
        except ValueError as e:
            return jsonify({
                'valid': False,
                'errors': [str(e)]
            })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/status', methods=['POST'])
@token_required
def update_invoice_status():
    """Update invoice status"""
    db = get_current_session()
    try:
        user_id = g.user_id
        data = request.get_json()
        paypal_invoice_id = data.get('paypalInvoiceId')
        new_status = data.get('status')
        
        if not paypal_invoice_id or not new_status:
            return jsonify({'error': 'Missing paypalInvoiceId or status'}), 400
        
        # Update status in database
        invoice_message_service = InvoiceMessageService(db)
        result = invoice_message_service.update_invoice_status(user_id, paypal_invoice_id, new_status)
        
        if not result:
            return jsonify({'error': 'Invoice not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Invoice status updated successfully',
            'data': result
        })
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/status/<paypal_invoice_id>', methods=['PUT'])
@token_required
def update_invoice_status_by_id(paypal_invoice_id):
    """Update invoice status by PayPal invoice ID"""
    try:
        if not paypal_invoice_id:
            return jsonify({'error': 'PayPal invoice ID is required'}), 400
            
        data = request.json or {}
        new_status = data.get('status')
        
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
            
        # Validate status
        valid_statuses = ['DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID', 'CANCELLED']
        if new_status not in valid_statuses:
            return jsonify({'error': 'Invalid status'}), 400
            
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Update status in database
        invoice_message_service = InvoiceMessageService(get_current_session())
        result = invoice_message_service.update_invoice_status(user_id, paypal_invoice_id, new_status)
        
        if not result:
            return jsonify({'error': 'Invoice not found'}), 404
        
        return jsonify({
            'success': True,
            'message': f'Invoice status updated to {new_status}',
            'data': result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/refresh', methods=['GET'])
@token_required
def refresh_invoices():
    """Refresh invoices for the authenticated user"""
    try:
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Refresh invoices from database
        invoice_message_service = InvoiceMessageService(get_current_session())
        refresh_result = invoice_message_service.refresh_invoices(user_id)
        
        # Get updated lists
        pending_invoices = invoice_message_service.get_pending_invoices(user_id)
        history_invoices = invoice_message_service.get_history_invoices(user_id)
        
        return jsonify({
            'success': True,
            'message': f'Refreshed {refresh_result.get("updated_count", 0)} invoices',
            'data': {
                'pending': pending_invoices,
                'history': history_invoices
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/send/<paypal_invoice_id>', methods=['POST'])
@token_required
def send_invoice(paypal_invoice_id):
    """Send invoice by PayPal invoice ID"""
    try:
        if not paypal_invoice_id:
            return jsonify({'error': 'PayPal invoice ID is required'}), 400
            
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Send invoice
        invoice_message_service = InvoiceMessageService(get_current_session())
        result = invoice_message_service.send_invoice(user_id, paypal_invoice_id)
        
        if not result:
            return jsonify({'error': 'Invoice not found'}), 404
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/pending', methods=['GET'])
@token_required
def get_pending_invoices():
    """Get pending invoices for the authenticated user"""
    db = get_current_session()
    try:
        user_id = g.user_id
        
        # Get pending invoices from database
        invoice_message_service = InvoiceMessageService(db)
        pending_invoices = invoice_message_service.get_pending_invoices(user_id)
        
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
    """Get completed invoices for the authenticated user"""
    db = get_current_session()
    try:
        user_id = g.user_id
        
        # Get history invoices from database
        invoice_message_service = InvoiceMessageService(db)
        history_invoices = invoice_message_service.get_history_invoices(user_id)
        
        return jsonify({
            'success': True,
            'data': history_invoices
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/details/<paypal_invoice_id>', methods=['GET'])
@token_required
def get_invoice_details(paypal_invoice_id):
    """Get detailed invoice information by PayPal invoice ID"""
    db = get_current_session()
    try:
        user_id = g.user_id
        
        # Get invoice details from database
        invoice_message_service = InvoiceMessageService(db)
        invoice_message = invoice_message_service.get_invoice_message_by_paypal_id(user_id, paypal_invoice_id)
        
        if not invoice_message:
            return jsonify({'error': 'Invoice not found'}), 404
        
        return jsonify({
            'success': True,
            'data': invoice_message
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/bulk-status-update', methods=['POST'])
@token_required
def bulk_status_update():
    """Update status for multiple invoices"""
    db = get_current_session()
    try:
        user_id = g.user_id
        data = request.get_json()
        updates = data.get('updates', [])
        
        if not updates:
            return jsonify({'error': 'No updates provided'}), 400
        
        # Validate updates format
        for update in updates:
            if not update.get('paypalInvoiceId') or not update.get('status'):
                return jsonify({'error': 'Invalid update format'}), 400
        
        # Process updates
        invoice_message_service = InvoiceMessageService(db)
        results = []
        
        for update in updates:
            try:
                result = invoice_message_service.update_invoice_status(
                    user_id, 
                    update['paypalInvoiceId'], 
                    update['status']
                )
                if result:
                    results.append({
                        'paypalInvoiceId': update['paypalInvoiceId'],
                        'status': update['status'],
                        'success': True
                    })
                else:
                    results.append({
                        'paypalInvoiceId': update['paypalInvoiceId'],
                        'status': update['status'],
                        'success': False,
                        'error': 'Invoice not found'
                    })
            except Exception as e:
                results.append({
                    'paypalInvoiceId': update['paypalInvoiceId'],
                    'status': update['status'],
                    'success': False,
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'message': 'Bulk status update completed',
            'data': results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/search', methods=['POST'])
@token_required
def search_invoices():
    """Search invoices by various criteria"""
    db = get_current_session()
    try:
        user_id = g.user_id
        data = request.get_json()
        
        # Get search parameters
        status = data.get('status')
        date_from = data.get('dateFrom')
        date_to = data.get('dateTo')
        search_term = data.get('searchTerm')
        
        # Get all invoices for the user
        invoice_message_service = InvoiceMessageService(db)
        all_invoices = invoice_message_service.get_all_invoices(user_id)
        
        # Apply filters
        filtered_invoices = []
        for invoice in all_invoices:
            # Status filter
            if status and invoice['status'].lower() != status.lower():
                continue
            
            # Date range filter
            if date_from or date_to:
                invoice_date = invoice.get('created_at')
                if invoice_date:
                    if date_from and invoice_date < date_from:
                        continue
                    if date_to and invoice_date > date_to:
                        continue
            
            # Search term filter
            if search_term:
                search_lower = search_term.lower()
                invoice_number = invoice.get('invoice_number', '').lower()
                if search_lower not in invoice_number:
                    continue
            
            filtered_invoices.append(invoice)
        
        return jsonify({
            'success': True,
            'data': filtered_invoices
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/export-all', methods=['POST'])
@token_required
def export_all_invoices():
    """Export all invoices for the authenticated user"""
    db = get_current_session()
    try:
        user_id = g.user_id
        data = request.get_json()
        format_type = data.get('format', 'pdf')  # Default to PDF
        
        if format_type not in ['pdf', 'xml']:
            return jsonify({'error': 'Invalid format. Use "pdf" or "xml"'}), 400
        
        # Get all invoices for the user
        invoice_message_service = InvoiceMessageService(db)
        all_invoices = invoice_message_service.get_all_invoices(user_id)
        
        if not all_invoices:
            return jsonify({'error': 'No invoices found'}), 404
        
        # Create combined export
        # This is a simplified version - in a real implementation, you might want to
        # create a zip file with multiple invoices or a combined report
        combined_data = {
            'user_id': user_id,
            'export_date': datetime.now().isoformat(),
            'total_invoices': len(all_invoices),
            'invoices': all_invoices
        }
        
        # For now, return the first invoice as an example
        # In a real implementation, you'd create a proper combined export
        if all_invoices:
            first_invoice = all_invoices[0]
            invoice_data = first_invoice['invoice_data']
            invoice_data['paypal_invoice_id'] = first_invoice.get('paypal_invoice_id', '')
            invoice_data['invoiceNumber'] = first_invoice.get('invoice_number', '')
            invoice_data['issueDate'] = invoice_data.get('issueDate') or first_invoice.get('created_at', '')
            
            invoice_content = InvoiceService.export_from_form_data(invoice_data, format_type)
            
            # Prepare file response
            file_buffer = BytesIO(invoice_content)
            file_buffer.seek(0)
            
            # Set appropriate filename and content type
            if format_type == 'pdf':
                filename = f"all_invoices_{user_id}.pdf"
                mimetype = 'application/pdf'
            else:
                filename = f"all_invoices_{user_id}.xml"
                mimetype = 'application/xml'
            
            return send_file(
                file_buffer,
                as_attachment=True,
                download_name=filename,
                mimetype=mimetype
            )
        
        return jsonify({'error': 'No invoices to export'}), 404
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })


# Auto-refresh management endpoints
@invoice_bp.route('/auto-refresh/start', methods=['POST'])
@token_required
def start_auto_refresh():
    """Start auto-refresh service"""
    try:
        data = request.json or {}
        interval = data.get('interval', 300)  # Default 5 minutes
        
        result = auto_refresh_service.start_auto_refresh(interval)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/auto-refresh/stop', methods=['POST'])
@token_required
def stop_auto_refresh():
    """Stop auto-refresh service"""
    try:
        result = auto_refresh_service.stop_auto_refresh()
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/auto-refresh/status', methods=['GET'])
@token_required
def get_auto_refresh_status():
    """Get auto-refresh service status"""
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
        if not request.json:
            return jsonify({'error': 'Request data is required'}), 400
            
        data = request.json
        interval = data.get('interval')
        
        if not interval:
            return jsonify({'error': 'Interval is required'}), 400
            
        result = auto_refresh_service.set_interval(interval)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/test-email', methods=['POST'])
@token_required
def test_email():
    """Send test email"""
    try:
        if not request.json:
            return jsonify({'error': 'Request data is required'}), 400
            
        data = request.json
        notification_email = data.get('notification_email')
        
        if not notification_email:
            return jsonify({'error': 'Notification email is required'}), 400
            
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Get user repository to find user
        user_repo = UserRepository(get_current_session())
        user = user_repo.find_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        # Send test email
        test_data = {
            'invoice_number': 'TEST-001',
            'amount': '$100.00',
            'username': user.username
        }
        success = email_service.send_test_email(notification_email, test_data)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Test email sent successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to send test email'
            }), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/send-reminder/<invoice_number>', methods=['POST'])
@token_required
def send_reminder_email(invoice_number):
    """Send reminder email for an invoice"""
    try:
        if not invoice_number:
            return jsonify({'error': 'Invoice number is required'}), 400
            
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Get invoice message service
        invoice_message_service = InvoiceMessageService(get_current_session())
        
        # Get invoice data for reminder
        invoice_data = invoice_message_service.get_invoice_for_reminder(user_id, invoice_number)
        
        if not invoice_data:
            return jsonify({'error': 'Invoice not found'}), 404
            
        # Get custom content from request
        custom_content = request.json or {}
        subject = custom_content.get('subject', 'Payment Reminder')
        body = custom_content.get('body', 'Please pay your invoice')
        
        # Send reminder email
        reminder_data = {
            'invoice_number': invoice_number,
            'customer_name': invoice_data['customer_name'],
            'sender_name': invoice_data['sender_name'],
            'total_amount': invoice_data['total_amount']
        }
        
        custom_content = {
            'subject': subject,
            'body': body
        }
        
        success = email_service.send_reminder_email(
            invoice_data['customer_email'],
            reminder_data,
            custom_content
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': f"Reminder email sent successfully to {invoice_data['customer_email']}"
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to send reminder email'
            }), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/get-reminder-data/<invoice_number>', methods=['GET'])
@token_required
def get_reminder_data(invoice_number):
    """Get reminder data for an invoice"""
    try:
        if not invoice_number:
            return jsonify({'error': 'Invoice number is required'}), 400
            
        # Get current user ID from JWT token
        user_id = g.user_id
        
        # Get invoice message service
        invoice_message_service = InvoiceMessageService(get_current_session())
        
        # Get invoice data for reminder
        invoice_data = invoice_message_service.get_invoice_for_reminder(user_id, invoice_number)
        
        if not invoice_data:
            return jsonify({'error': 'Invoice not found'}), 404
            
        # Add default template
        reminder_data = {
            **invoice_data,
            'default_template': {
                'subject': 'Payment Reminder',
                'body': 'Please pay your invoice'
            }
        }
        
        return jsonify({
            'success': True,
            'data': reminder_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500