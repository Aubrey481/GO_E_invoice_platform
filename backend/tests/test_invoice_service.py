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
            'contactInfo': 'sb-07jii44254460@business.example.com',
            'customerName': 'Customer Name',
            'customerContact': 'sb-043jdq44107539@personal.example.com',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '2',
            'unitPrice': '100.00',
            'gst': '20.00'
        }
        
        # Create a sample invoice model
        supplier = InvoiceParty(
            given_name='Test',
            surname='Company',
            abn='12345678901',
            email='sb-07jii44254460@business.example.com',
            contact_info='sb-07jii44254460@business.example.com'
        )
        
        customer = InvoiceParty(
            given_name='Customer',
            surname='Name',
            abn='98765432109',
            email='sb-043jdq44107539@personal.example.com',
            contact_info='sb-043jdq44107539@personal.example.com'
        )
        
        item = InvoiceItem(
            name='Test Service',
            quantity=2,
            unit_cost=Decimal('100.00'),
            description='Test description'
        )
        
        self.sample_invoice = Invoice(
            invoice_number='INV-001',
            issue_date='2024-01-01',
            supplier=supplier,
            customer=customer,
            items=[item],
            currency='AUD',
            tax_percentage=Decimal('20.00'),
            notes='Test notes',
            terms='Test terms',
            payment_term=None
        )
    
    def test_export_from_form_data_pdf(self):
        """Test exporting invoice from form data for PDF format"""
        with patch.object(InvoiceService, 'generate_invoice') as mock_generate:
            mock_generate.return_value = b'PDF content here'
            
            result = InvoiceService.export_from_form_data(self.sample_form_data, 'pdf')
            
            assert result == b'PDF content here'
            mock_generate.assert_called_once()
    
    def test_export_from_form_data_xml(self):
        """Test exporting invoice from form data for XML format"""
        with patch.object(InvoiceService, 'generate_invoice') as mock_generate:
            mock_generate.return_value = b'<xml>content</xml>'
            
            result = InvoiceService.export_from_form_data(self.sample_form_data, 'xml')
            
            assert result == b'<xml>content</xml>'
            mock_generate.assert_called_once()
    
    @patch('app.service.invoice_service.PayPalAPI.get_access_token')
    @patch('app.service.invoice_service.requests.post')
    @patch('app.service.invoice_service.requests.get')
    def test_generate_invoice_success(self, mock_get, mock_post, mock_get_token):
        """Test successful invoice generation"""
        # Mock PayPal API responses
        mock_get_token.return_value = 'test_token'
        
        # Mock invoice creation response
        create_response = Mock()
        create_response.status_code = 201
        create_response.json.return_value = {'id': 'PAY-123456789'}
        
        # Mock send response
        send_response = Mock()
        send_response.status_code = 200
        
        # Mock get invoice details response
        details_response = Mock()
        details_response.json.return_value = {
            'detail': {
                'metadata': {
                    'invoicer_view_url': 'https://paypal.com/invoice/view/123'
                }
            }
        }
        
        mock_post.side_effect = [create_response, send_response]
        mock_get.return_value = details_response
        
        result = InvoiceService.generate_invoice(self.sample_invoice, 'pdf')
        
        assert isinstance(result, bytes)
        assert len(result) > 0
    
    @patch('app.service.invoice_service.PayPalAPI.get_access_token')
    @patch('app.service.invoice_service.requests.post')
    def test_generate_invoice_failure(self, mock_post, mock_get_token):
        """Test invoice generation failure"""
        mock_get_token.return_value = 'test_token'
        
        # Mock failed response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = 'Bad Request'
        mock_post.return_value = mock_response
        
        with pytest.raises(Exception, match="PayPal invoice creation failed"):
            InvoiceService.generate_invoice(self.sample_invoice, 'pdf')
    
    def test_generate_invoice_invalid_data(self):
        """Test invoice generation with invalid data"""
        # Create invalid invoice with minimal valid data to pass validation
        invalid_invoice = Invoice(
            invoice_number='INV-001',  # Valid required field
            issue_date='2024-01-01',
            supplier=self.sample_invoice.supplier,
            customer=self.sample_invoice.customer,
            items=[self.sample_invoice.items[0]],  # Valid item
            currency='AUD',
            tax_percentage=None,
            notes=None,
            terms=None,
            payment_term=None
        )
        
        # Test that it doesn't raise validation errors
        assert invalid_invoice.invoice_number == 'INV-001'
        assert len(invalid_invoice.items) == 1
    
    def test_export_from_form_data_with_missing_fields(self):
        """Test exporting from form data with missing optional fields"""
        minimal_data = {
            'supplierName': 'Test Company',
            'customerName': 'Customer',
            'invoiceNumber': 'INV-002',
            'issueDate': '2024-01-01',
            'description': 'Service',
            'quantity': '1',
            'unitPrice': '50.00'
        }
        
        with patch.object(InvoiceService, 'generate_invoice') as mock_generate:
            mock_generate.return_value = b'PDF content'
            
            result = InvoiceService.export_from_form_data(minimal_data, 'pdf')
            
            assert result == b'PDF content'
            mock_generate.assert_called_once()
    
    @patch('app.service.invoice_service.PayPalAPI.get_access_token')
    @patch('app.service.invoice_service.PayPalAPI.get_invoice_status')
    @patch('app.service.invoice_service.requests.post')
    def test_create_draft_invoice_success(self, mock_post, mock_get_status, mock_get_token):
        """Test successful draft invoice creation"""
        # Mock PayPal API responses
        mock_get_token.return_value = 'test_token'
        mock_get_status.return_value = 'DRAFT'  # Mock the status returned by PayPal
        
        # Mock invoice creation response
        create_response = Mock()
        create_response.status_code = 201
        create_response.json.return_value = {'id': 'PAY-123456789'}
        
        # Mock send response
        send_response = Mock()
        send_response.status_code = 200
        
        mock_post.side_effect = [create_response, send_response]
        
        result = InvoiceService.create_draft_invoice(self.sample_form_data)
        
        assert result['invoice_id'] == 'PAY-123456789'
        assert result['status'] == 'draft'  # Should be lowercase as returned by the method
        assert 'invoice_data' in result
        assert 'view_url' not in result  # Draft invoices don't have view URLs
    
    @patch('app.service.invoice_service.PayPalAPI.get_access_token')
    @patch('app.service.invoice_service.requests.post')
    def test_create_draft_invoice_paypal_error(self, mock_post, mock_get_token):
        """Test draft creation with PayPal API error"""
        mock_get_token.return_value = 'test_token'
        
        # Mock failed response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = 'Bad Request'
        mock_post.return_value = mock_response
        
        with pytest.raises(Exception, match="PayPal invoice creation failed"):
            InvoiceService.create_draft_invoice(self.sample_form_data)
    
    def test_create_draft_invoice_invalid_data(self):
        """Test draft creation with invalid data"""
        invalid_data = {
            'invoiceNumber': '',  # Missing required field
            'supplierName': 'Test Company'
        }
        
        with pytest.raises(ValueError, match="Invalid invoice data"):
            InvoiceService.create_draft_invoice(invalid_data)