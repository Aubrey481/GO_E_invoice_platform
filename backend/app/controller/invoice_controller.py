from flask import Blueprint, request, jsonify, send_file
from pydantic import ValidationError
from app.service.invoice_service import InvoiceService
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data
from io import BytesIO


invoice_bp = Blueprint('invoice', __name__)


@invoice_bp.route('/generate', methods=['POST'])
def generate_invoice():
    """Generate invoice in PDF or XML format"""
    try:
        data = request.get_json()
        format_type = data.get('format', 'pdf')  # Default to PDF
        
        if format_type not in ['pdf', 'xml']:
            return jsonify({'error': 'Invalid format. Use "pdf" or "xml"'}), 400
        
        # Generate invoice using the convenience method
        invoice_content = InvoiceService.generate_from_form_data(data, format_type)
        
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