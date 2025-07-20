from flask import Blueprint, request, jsonify, send_file, session
from pydantic import ValidationError
from app.service.invoice_service import InvoiceService
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data
from app.database import SessionLocal
from app.service.invoice_message_service import InvoiceMessageService
from io import BytesIO


invoice_bp = Blueprint('invoice', __name__)


@invoice_bp.route('/generate', methods=['POST'])
def create_draft_invoice():
    """Create a draft invoice in PayPal and store in database"""
    db = SessionLocal()
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        data = request.get_json()
        user_id = session['user_id']
        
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
def export_invoice():
    """Export invoice in PDF or XML format"""
    try:
        data = request.get_json()
        format_type = data.get('format', 'pdf')  # Default to PDF
        
        if format_type not in ['pdf', 'xml']:
            return jsonify({'error': 'Invalid format. Use "pdf" or "xml"'}), 400
        
        # Export invoice using the convenience method
        invoice_content = InvoiceService.export_from_form_data(data, format_type)
        
        # Prepare file response
        file_buffer = BytesIO(invoice_content)
        file_buffer.seek(0)
        
        # Set appropriate filename and content type
        if format_type == 'pdf':
            filename = f"invoice_{data.get('invoiceNumber', 'draft')}.pdf"
            mimetype = 'application/pdf'
        else:
            filename = f"invoice_{data.get('invoiceNumber', 'draft')}.xml"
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


@invoice_bp.route('/preview', methods=['POST'])
def preview_invoice():
    """Preview invoice data before generation"""
    try:
        data = request.get_json()
        
        # Create invoice model (Pydantic will handle validation)
        invoice = create_invoice_from_form_data(data)
        
        # Prepare preview data using utility function
        preview_data = create_preview_data(invoice)
        
        return jsonify({'preview': preview_data})
        
    except ValidationError as e:
        return jsonify({'error': f'Invalid invoice data: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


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
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@invoice_bp.route('/pending', methods=['GET'])
def get_pending_invoices():
    """Get pending invoices (DRAFT and SENT status)"""
    db = SessionLocal()
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user_id = session['user_id']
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
def get_history_invoices():
    """Get history invoices (PAID and MARKED_AS_PAID status)"""
    db = SessionLocal()
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user_id = session['user_id']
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
def update_invoice_status(paypal_invoice_id):
    db = SessionLocal()
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user_id = session['user_id']
        data = request.get_json()
        new_status = data.get('status')
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        valid_statuses = ["DRAFT", "SENT", "PAID", "MARKED_AS_PAID"]
        if new_status not in valid_statuses:
            return jsonify({'error': f'Invalid status. Must be one of: {valid_statuses}'}), 400
        invoice_message_service = InvoiceMessageService(db)
        updated_invoice = invoice_message_service.update_invoice_status(user_id, paypal_invoice_id, new_status)
        return jsonify({
            'success': True,
            'message': f'Invoice status updated to {new_status}',
            'data': updated_invoice
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/refresh', methods=['GET'])
def refresh_invoices():
    """Refresh invoice statuses from PayPal API and return updated unfinished invoices"""
    db = SessionLocal()
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user_id = session['user_id']
        invoice_message_service = InvoiceMessageService(db)
        refresh_result = invoice_message_service.refresh_invoices(user_id=user_id)
        
        return jsonify({
            'success': True,
            'message': f'Refreshed {refresh_result["updated_count"]} invoices',
            'data': refresh_result
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@invoice_bp.route('/send/<paypal_invoice_id>', methods=['POST'])
def send_invoice(paypal_invoice_id):
    db = SessionLocal()
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        user_id = session['user_id']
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
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()