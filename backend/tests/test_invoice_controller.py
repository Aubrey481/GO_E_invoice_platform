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
            'supplierName': 'Test Company',
            'abn': '12345678901',
            'contactInfo': 'test@company.com',
            'customerName': 'Customer Name',
            'customerContact': 'customer@email.com',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '2',
            'unitPrice': '100.00',
            'gst': '20.00',
            'format': 'pdf'
        }
    
    @patch('app.controller.invoice_controller.InvoiceService.generate_from_form_data')
    def test_generate_invoice_pdf_success(self, mock_generate, client):
        """Test successful PDF invoice generation"""
        # Mock service response
        mock_generate.return_value = b'PDF content'
        
        response = client.post(
            '/invoice/generate',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        assert response.content_type == 'application/pdf'
        assert b'PDF content' in response.data
        
        # Verify service was called correctly
        mock_generate.assert_called_once_with(self.valid_invoice_data, 'pdf')
    
    @patch('app.controller.invoice_controller.InvoiceService.generate_from_form_data')
    def test_generate_invoice_xml_success(self, mock_generate, client):
        """Test successful XML invoice generation"""
        # Mock service response
        mock_generate.return_value = b'<xml>content</xml>'
        
        xml_data = self.valid_invoice_data.copy()
        xml_data['format'] = 'xml'
        
        response = client.post(
            '/invoice/generate',
            data=json.dumps(xml_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        assert 'application/xml' in response.content_type
        assert b'<xml>content</xml>' in response.data
        
        # Verify service was called correctly
        mock_generate.assert_called_once_with(xml_data, 'xml')
    
    def test_generate_invoice_invalid_format(self, client):
        """Test invalid format rejection"""
        invalid_data = self.valid_invoice_data.copy()
        invalid_data['format'] = 'invalid'
        
        response = client.post(
            '/invoice/generate',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Invalid format' in data['error']
    
    def test_generate_invoice_default_format(self, client):
        """Test default format when not specified"""
        data_without_format = self.valid_invoice_data.copy()
        del data_without_format['format']
        
        with patch('app.controller.invoice_controller.InvoiceService.generate_from_form_data') as mock_generate:
            mock_generate.return_value = b'PDF content'
            
            response = client.post(
                '/invoice/generate',
                data=json.dumps(data_without_format),
                content_type='application/json'
            )
            
            assert response.status_code == 200
            # Should default to PDF
            mock_generate.assert_called_once_with(data_without_format, 'pdf')
    
    @patch('app.controller.invoice_controller.InvoiceService.generate_from_form_data')
    def test_generate_invoice_service_error(self, mock_generate, client):
        """Test handling of service errors"""
        # Mock service raising exception
        mock_generate.side_effect = Exception("API Error")
        
        response = client.post(
            '/invoice/generate',
            data=json.dumps(self.valid_invoice_data),
            content_type='application/json'
        )
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'API Error' in data['error']
    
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
        invalid_data['supplierName'] = ''  # Missing required field
        
        response = client.post(
            '/invoice/validate',
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is False
        assert len(data['errors']) > 0
    
    def test_generate_invoice_malformed_json(self, client):
        """Test handling of malformed JSON"""
        response = client.post(
            '/invoice/generate',
            data='invalid json',
            content_type='application/json'
        )
        
        assert response.status_code == 500
    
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
        assert preview['total'] == 220.0
    
    def test_preview_invoice_missing_fields(self, client):
        """Test preview with missing required fields"""
        incomplete_data = {
            'supplierName': 'Test Company'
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
            'supplierName': 'Test Company',
            'customerName': 'Customer',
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
        assert preview['total'] == 84.15  # 76.5 + 7.65
    
    def test_preview_invoice_zero_gst(self, client):
        """Test preview with zero GST"""
        test_data = {
            'supplierName': 'Test Company',
            'customerName': 'Customer',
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
        """Test preview with invalid number values"""
        test_data = {
            'supplierName': 'Test Company',
            'customerName': 'Customer',
            'description': 'Service',
            'quantity': 'invalid',
            'unitPrice': '50.00'
        }
        
        response = client.post(
            '/invoice/preview',
            data=json.dumps(test_data),
            content_type='application/json'
        )
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data