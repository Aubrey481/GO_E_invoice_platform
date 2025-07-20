import pytest
import json
import os
from unittest.mock import patch, Mock
from flask import Flask
from app.controller.invoice_controller import invoice_bp


@pytest.fixture
def app():
    """Create Flask app for testing"""
    app = Flask(__name__)
    app.register_blueprint(invoice_bp, url_prefix='/invoice')
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test'  # Enable session support
    return app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


class TestInvoiceController:
    """Test cases for Invoice Controller"""
    
    def setup_method(self):
        """Setup test data"""
        self.valid_invoice_data = {
            'supplierName': 'Test Company',  # Use supplierName instead of supplierGivenName
            'abn': '12345678901',
            'supplierEmail': 'sb-07jii44254460@business.example.com',
            'customerName': 'Customer Name',  # Use customerName instead of customerGivenName
            'customerEmail': 'sb-043jdq44107539@personal.example.com',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '2',
            'unitPrice': '100.00',
            'gst': '20.00',
            'format': 'pdf'
        }
    
    @patch('app.controller.invoice_controller.InvoiceService.create_draft_invoice_with_storage')
    def test_create_draft_invoice_success(self, mock_create_draft, client):
        """Test successful draft invoice creation"""
        # Mock service response
        mock_create_draft.return_value = {
            'success': True,
            'paypal_invoice_id': 'PAY-123456789',
            'status': 'DRAFT',
            'database_id': 1,
            'preview_data': {'invoice_number': 'INV-001'}
        }
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.post(
            '/invoice/generate',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'Draft invoice created successfully' in data['message']
        assert data['data']['paypal_invoice_id'] == 'PAY-123456789'
        assert data['data']['status'] == 'DRAFT'
        assert 'database_id' in data['data']
        assert 'preview_data' in data['data']
        
        # Verify service was called correctly
        mock_create_draft.assert_called_once()
    
    @patch('app.controller.invoice_controller.InvoiceService.create_draft_invoice_with_storage')
    def test_create_draft_invoice_service_error(self, mock_create_draft, client):
        """Test handling of service errors in draft creation"""
        # Mock service raising exception
        mock_create_draft.side_effect = ValueError("API Error")
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.post(
            '/invoice/generate',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'API Error' in data['error']
    
    @patch('app.controller.invoice_controller.InvoiceService.export_from_form_data')
    def test_export_invoice_pdf_success(self, mock_export, client):
        """Test successful PDF invoice export"""
        # Mock service response
        mock_export.return_value = b'PDF content'
        
        response = client.post(
            '/invoice/export',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        assert response.content_type == 'application/pdf'
        assert b'PDF content' in response.data
        
        # Verify service was called correctly
        mock_export.assert_called_once_with(self.valid_invoice_data, 'pdf')
    
    @patch('app.controller.invoice_controller.InvoiceService.export_from_form_data')
    def test_export_invoice_xml_success(self, mock_export, client):
        """Test successful XML invoice export"""
        # Mock service response
        mock_export.return_value = b'<xml>content</xml>'
        
        xml_data = self.valid_invoice_data.copy()
        xml_data['format'] = 'xml'
        
        response = client.post(
            '/invoice/export',
            data=json.dumps(xml_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        assert 'application/xml' in response.content_type
        assert b'<xml>content</xml>' in response.data
        
        # Verify service was called correctly
        mock_export.assert_called_once_with(xml_data, 'xml')
    
    def test_export_invoice_invalid_format(self, client):
        """Test invalid format rejection in export"""
        invalid_data = self.valid_invoice_data.copy()
        invalid_data['format'] = 'invalid'
        
        response = client.post(
            '/invoice/export',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Invalid format' in data['error']
    
    def test_export_invoice_default_format(self, client):
        """Test default format when not specified in export"""
        data_without_format = self.valid_invoice_data.copy()
        del data_without_format['format']
        
        with patch('app.controller.invoice_controller.InvoiceService.export_from_form_data') as mock_export:
            mock_export.return_value = b'PDF content'
            
            response = client.post(
                '/invoice/export',
                data=json.dumps(data_without_format),
                content_type='application/json'
            )
            
            assert response.status_code == 200
            # Should default to PDF
            mock_export.assert_called_once_with(data_without_format, 'pdf')
    
    @patch('app.controller.invoice_controller.InvoiceService.export_from_form_data')
    def test_export_invoice_service_error(self, mock_export, client):
        """Test handling of service errors in export"""
        # Mock service raising exception
        mock_export.side_effect = Exception("API Error")
        
        response = client.post(
            '/invoice/export',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'API Error' in data['error']
    
    def test_export_invoice_malformed_json(self, client):
        """Test handling of malformed JSON in export"""
        response = client.post(
            '/invoice/export',
            data='invalid json',
            content_type='application/json'
        )
        
        assert response.status_code == 500
    
    def test_validate_invoice_success(self, client):
        """Test successful invoice validation"""
        response = client.post(
            '/invoice/validate',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert len(data['errors']) == 0
    
    def test_validate_invoice_with_errors(self, client):
        """Test invoice validation with errors"""
        invalid_data = self.valid_invoice_data.copy()
        invalid_data['invoiceNumber'] = ''  # Missing required field
        
        response = client.post(
            '/invoice/validate',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is False
        assert len(data['errors']) > 0
    
    def test_preview_invoice_success(self, client):
        """Test successful invoice preview"""
        response = client.post(
            '/invoice/preview',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        preview = data['preview']
        assert preview['invoice_number'] == 'INV-001'
        assert preview['supplier'] == 'Test Company'
        assert preview['customer'] == 'Customer Name'
        assert preview['description'] == 'Test Service'
        assert preview['quantity'] == 2
        assert preview['unit_price'] == 100.0
        assert preview['subtotal'] == 200.0
        assert preview['gst'] == 20.0
        assert preview['total'] == 240.0  # 200.0 + (20% of 200.0 = 40.0)
    
    def test_preview_invoice_missing_fields(self, client):
        """Test preview with missing required fields"""
        incomplete_data = {
            'supplierGivenName': 'Test'
            # Missing other required fields
        }
        
        response = client.post(
            '/invoice/preview',
            data=json.dumps(incomplete_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Invalid invoice data' in data['error']
    
    def test_preview_invoice_calculation(self, client):
        """Test preview calculations with different values"""
        test_data = {
            'supplierGivenName': 'Test',
            'supplierSurname': 'Company',
            'customerGivenName': 'Customer',
            'customerSurname': 'Name',
            'invoiceNumber': 'INV-002',
            'issueDate': '2024-01-01',
            'description': 'Service',
            'quantity': '3',
            'unitPrice': '25.50',
            'gst': '7.65'
        }
        
        response = client.post(
            '/invoice/preview',
            data=json.dumps(test_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        preview = data['preview']
        assert preview['quantity'] == 3
        assert preview['unit_price'] == 25.5
        assert preview['subtotal'] == 76.5  # 3 * 25.5
        assert preview['gst'] == 7.65
        assert preview['total'] == 82.35  # 76.5 + (7.65% of 76.5 = 5.85)
    
    def test_preview_invoice_zero_gst(self, client):
        """Test preview with zero GST"""
        test_data = {
            'supplierGivenName': 'Test',
            'supplierSurname': 'Company',
            'customerGivenName': 'Customer',
            'customerSurname': 'Name',
            'invoiceNumber': 'INV-003',
            'issueDate': '2024-01-01',
            'description': 'Service',
            'quantity': '2',
            'unitPrice': '50.00'
            # No GST field
        }
        
        response = client.post(
            '/invoice/preview',
            data=json.dumps(test_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        preview = data['preview']
        assert preview['subtotal'] == 100.0
        assert preview['gst'] == 0.0
        assert preview['total'] == 100.0
    
    def test_preview_invoice_invalid_numbers(self, client):
        """Test preview with invalid numeric values"""
        invalid_data = self.valid_invoice_data.copy()
        invalid_data['quantity'] = 'invalid'
        invalid_data['unitPrice'] = 'not_a_number'
        
        response = client.post(
            '/invoice/preview',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        assert response.status_code == 500
    
    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_get_pending_invoices_success(self, mock_service_class, client):
        """Test successful pending invoices retrieval"""
        # Mock service
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        
        # Mock response data
        mock_pending_invoices = [
            {
                'id': 1,
                'paypal_invoice_id': 'PAY-123456789',
                'invoice_number': 'INV-001',
                'status': 'DRAFT',
                'preview_data': {'invoice_number': 'INV-001'},
                'created_at': '2024-01-01T00:00:00'
            },
            {
                'id': 2,
                'paypal_invoice_id': 'PAY-987654321',
                'invoice_number': 'INV-002',
                'status': 'SENT',
                'preview_data': {'invoice_number': 'INV-002'},
                'created_at': '2024-01-02T00:00:00'
            }
        ]
        
        mock_service.get_pending_invoices.return_value = mock_pending_invoices
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.get('/invoice/pending')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert len(data['data']) == 2
        assert data['data'][0]['status'] == 'DRAFT'
        assert data['data'][1]['status'] == 'SENT'
        
        # Verify service was called
        mock_service.get_pending_invoices.assert_called_once()
    
    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_get_history_invoices_success(self, mock_service_class, client):
        """Test successful history invoices retrieval"""
        # Mock service
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        
        # Mock response data
        mock_history_invoices = [
            {
                'id': 1,
                'paypal_invoice_id': 'PAY-123456789',
                'invoice_number': 'INV-001',
                'status': 'PAID',
                'preview_data': {'invoice_number': 'INV-001'},
                'created_at': '2024-01-01T00:00:00'
            },
            {
                'id': 2,
                'paypal_invoice_id': 'PAY-987654321',
                'invoice_number': 'INV-002',
                'status': 'MARKED_AS_PAID',
                'preview_data': {'invoice_number': 'INV-002'},
                'created_at': '2024-01-02T00:00:00'
            }
        ]
        
        mock_service.get_history_invoices.return_value = mock_history_invoices
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.get('/invoice/history')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert len(data['data']) == 2
        assert data['data'][0]['status'] == 'PAID'
        assert data['data'][1]['status'] == 'MARKED_AS_PAID'
        
        # Verify service was called
        mock_service.get_history_invoices.assert_called_once()
    
    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_update_invoice_status_success(self, mock_service_class, client):
        """Test successful invoice status update"""
        # Mock service
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        
        # Mock response data
        mock_updated_invoice = {
            'id': 1,
            'paypal_invoice_id': 'PAY-123456789',
            'invoice_number': 'INV-001',
            'status': 'SENT',
            'preview_data': {'invoice_number': 'INV-001'},
            'created_at': '2024-01-01T00:00:00'
        }
        
        mock_service.update_invoice_status.return_value = mock_updated_invoice
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.put(
            '/invoice/status/PAY-123456789',
            data=json.dumps({'status': 'SENT'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'Invoice status updated to SENT' in data['message']
        assert data['data']['status'] == 'SENT'
        
        # Verify service was called
        mock_service.update_invoice_status.assert_called_once_with(1, 'PAY-123456789', 'SENT')
    
    def test_update_invoice_status_missing_status(self, client):
        """Test status update with missing status field"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        response = client.put(
            '/invoice/status/PAY-123456789',
            data=json.dumps({}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Status is required' in data['error']
    
    def test_update_invoice_status_invalid_status(self, client):
        """Test status update with invalid status"""
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        response = client.put(
            '/invoice/status/PAY-123456789',
            data=json.dumps({'status': 'INVALID_STATUS'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Invalid status' in data['error']
    
    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_update_invoice_status_not_found(self, mock_service_class, client):
        """Test status update when invoice not found"""
        # Mock service
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        
        mock_service.update_invoice_status.side_effect = ValueError("Invoice with PayPal ID PAY-123456789 not found")
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.put(
            '/invoice/status/PAY-123456789',
            data=json.dumps({'status': 'SENT'}),
            content_type='application/json'
        )
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'Invoice with PayPal ID PAY-123456789 not found' in data['error']
    
    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_refresh_invoices_success(self, mock_service_class, client):
        """Test successful invoice refresh"""
        # Mock service response
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        mock_service.refresh_invoices.return_value = {
            'updated_count': 2,
            'unfinished_invoices': [
                {'id': 1, 'paypal_invoice_id': 'INV-123', 'status': 'DRAFT'}
            ],
            'completed_invoices': [
                {'id': 2, 'paypal_invoice_id': 'INV-456', 'status': 'PAID'}
            ]
        }
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.get('/invoice/refresh')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'Refreshed 2 invoices' in data['message']
        assert data['data']['updated_count'] == 2
        assert len(data['data']['unfinished_invoices']) == 1
        assert len(data['data']['completed_invoices']) == 1
        
        # Verify service was called correctly
        mock_service.refresh_invoices.assert_called_once()

    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_send_invoice_success(self, mock_service_class, client):
        """Test successful invoice sending"""
        # Mock service response
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        mock_service.send_invoice.return_value = {
            'success': True,
            'message': 'Invoice sent successfully',
            'invoice_id': 'INV2-TS4S-WZ36-PNQZ-P6HU',
            'status': 'SENT',
            'send_to_recipient': True,
            'send_to_invoicer': False,
            'invoice_data': {
                'id': 1,
                'paypal_invoice_id': 'INV2-TS4S-WZ36-PNQZ-P6HU',
                'status': 'SENT'
            }
        }
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.post(
            '/invoice/send/INV2-TS4S-WZ36-PNQZ-P6HU',
            data=json.dumps({
                'send_to_recipient': True,
                'send_to_invoicer': False
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'Invoice sent successfully' in data['message']
        assert data['data']['invoice_id'] == 'INV2-TS4S-WZ36-PNQZ-P6HU'
        assert data['data']['status'] == 'SENT'
        
        # Verify service was called correctly
        mock_service.send_invoice.assert_called_once_with(1, 'INV2-TS4S-WZ36-PNQZ-P6HU', True, False)

    @patch('app.controller.invoice_controller.InvoiceMessageService')
    def test_send_invoice_not_found(self, mock_service_class, client):
        """Test sending non-existent invoice"""
        # Mock service raising exception
        mock_service = Mock()
        mock_service_class.return_value = mock_service
        mock_service.send_invoice.side_effect = ValueError("Invoice not found")
        
        with client.session_transaction() as sess:
            sess['user_id'] = 1
        
        response = client.post(
            '/invoice/send/INVALID-ID',
            data=json.dumps({'send_to_recipient': True}),
            content_type='application/json'
        )
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'Invoice not found' in data['error']