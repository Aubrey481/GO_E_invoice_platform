import pytest
import os
from decimal import Decimal
from unittest.mock import patch, Mock
from app.service.invoice_service import InvoiceService
from app.models.invoice_model import Invoice, InvoiceItem, InvoiceParty


class TestInvoiceService:
    """Test cases for InvoiceService"""
    
    def setup_method(self):
        """Setup test data"""
        self.sample_form_data = {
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
            'gst': '20.00'
        }
        
        # Create a sample invoice model
        supplier = InvoiceParty(
            name='Test Company',
            abn='12345678901',
            contact_info='test@company.com'
        )
        
        customer = InvoiceParty(
            name='Customer Name',
            contact_info='customer@email.com'
        )
        
        item = InvoiceItem(
            name='Test Service',
            quantity=2,
            unit_cost=Decimal('100.00')
        )
        
        self.sample_invoice = Invoice(
            invoice_number='INV-001',
            issue_date='2024-01-01',
            supplier=supplier,
            customer=customer,
            items=[item],
            tax_amount=Decimal('20.00')
        )
    
    def test_generate_from_form_data_pdf(self):
        """Test generating invoice from form data for PDF format"""
        with patch.object(InvoiceService, 'API_KEY', 'test_key'), \
             patch('app.service.invoice_service.requests.post') as mock_post:
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.content = b'PDF content here'
            mock_post.return_value = mock_response
            
            result = InvoiceService.generate_from_form_data(self.sample_form_data, 'pdf')
            
            assert result == b'PDF content here'
            mock_post.assert_called_once()
    
    def test_generate_from_form_data_xml(self):
        """Test generating invoice from form data for XML format"""
        with patch.object(InvoiceService, 'API_KEY', 'test_key'), \
             patch('app.service.invoice_service.requests.post') as mock_post:
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.content = b'<xml>content</xml>'
            mock_post.return_value = mock_response
            
            result = InvoiceService.generate_from_form_data(self.sample_form_data, 'xml')
            
            assert result == b'<xml>content</xml>'
            
            # Verify the payload included format
            call_args = mock_post.call_args
            payload = call_args[1]['json']
            assert payload['format'] == 'ubl'
    
    @patch.dict(os.environ, {'INVOICE_GENERATOR_API_KEY': 'test_key'})
    @patch.object(InvoiceService, 'API_KEY', 'test_key')
    def test_build_headers_pdf(self):
        """Test building headers for PDF format"""
        headers = InvoiceService._build_headers('pdf')
        
        assert headers['Authorization'] == 'Bearer test_key'
        assert headers['Content-Type'] == 'application/json'
        assert 'Accept' not in headers
    
    @patch.dict(os.environ, {'INVOICE_GENERATOR_API_KEY': 'test_key'})
    @patch.object(InvoiceService, 'API_KEY', 'test_key')
    def test_build_headers_xml(self):
        """Test building headers for XML format"""
        headers = InvoiceService._build_headers('xml')
        
        assert headers['Authorization'] == 'Bearer test_key'
        assert headers['Content-Type'] == 'application/json'
        assert headers['Accept'] == 'application/xml'
    
    def test_generate_invoice_missing_api_key(self):
        """Test that missing API key raises ValueError"""
        with patch.object(InvoiceService, 'API_KEY', None):
            with pytest.raises(ValueError, match="INVOICE_GENERATOR_API_KEY environment variable is required"):
                InvoiceService.generate_invoice(self.sample_invoice)
    
    @patch.dict(os.environ, {'INVOICE_GENERATOR_API_KEY': 'test_key'})
    @patch.object(InvoiceService, 'API_KEY', 'test_key')
    @patch('app.service.invoice_service.requests.post')
    def test_generate_invoice_success(self, mock_post):
        """Test successful invoice generation"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b'PDF content here'
        mock_post.return_value = mock_response
        
        result = InvoiceService.generate_invoice(self.sample_invoice, 'pdf')
        
        assert result == b'PDF content here'
        mock_post.assert_called_once()
        
        # Verify the call arguments
        call_args = mock_post.call_args
        assert call_args[1]['json']['currency'] == 'AUD'
        assert call_args[1]['headers']['Authorization'] == 'Bearer test_key'
    
    @patch.dict(os.environ, {'INVOICE_GENERATOR_API_KEY': 'test_key'})
    @patch.object(InvoiceService, 'API_KEY', 'test_key')
    @patch('app.service.invoice_service.requests.post')
    def test_generate_invoice_failure(self, mock_post):
        """Test invoice generation failure"""
        # Mock failed response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = 'Bad Request'
        mock_post.return_value = mock_response
        
        with pytest.raises(Exception, match="Invoice generation failed: 400 - Bad Request"):
            InvoiceService.generate_invoice(self.sample_invoice, 'pdf')
    
    def test_generate_invoice_invalid_data(self):
        """Test invoice generation with invalid data"""
        # Create invalid invoice
        invalid_invoice = Invoice(
            invoice_number='',  # Missing required field
            issue_date='2024-01-01',
            supplier=self.sample_invoice.supplier,
            customer=self.sample_invoice.customer,
            items=[]  # No items
        )
        
        with patch.object(InvoiceService, 'API_KEY', 'test_key'):
            with pytest.raises(ValueError, match="Invalid invoice data"):
                InvoiceService.generate_invoice(invalid_invoice, 'pdf')
    
    def test_generate_from_form_data_with_missing_fields(self):
        """Test generating from form data with missing optional fields"""
        minimal_data = {
            'supplierName': 'Test Company',
            'customerName': 'Customer',
            'invoiceNumber': 'INV-002',
            'issueDate': '2024-01-01',
            'description': 'Service',
            'quantity': '1',
            'unitPrice': '50.00'
        }
        
        with patch.object(InvoiceService, 'API_KEY', 'test_key'), \
             patch('app.service.invoice_service.requests.post') as mock_post:
            
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.content = b'PDF content'
            mock_post.return_value = mock_response
            
            result = InvoiceService.generate_from_form_data(minimal_data, 'pdf')
            
            assert result == b'PDF content'
            
            # Verify the payload
            call_args = mock_post.call_args
            payload = call_args[1]['json']
            assert payload['from'] == 'Test Company\n\n'
            assert payload['to'] == 'Customer\n'
            assert payload['number'] == 'INV-002'
            assert 'tax' not in payload or payload['tax'] == 0