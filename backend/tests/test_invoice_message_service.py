# tests/test_invoice_message_service.py
import pytest
from unittest.mock import Mock, patch
from app.service.invoice_message_service import InvoiceMessageService
from app.models.invoice_message_model import InvoiceMessage


class TestInvoiceMessageService:
    """Test cases for InvoiceMessageService"""
    
    def setup_method(self):
        """Setup test data"""
        self.sample_form_data = {
            'supplierName': 'Test Company',
            'customerName': 'Customer Name',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '2',
            'unitPrice': '100.00',
            'gst': '20.00'
        }
        
        self.mock_db = Mock()
    
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_create_invoice_message(self, mock_repo_class):
        """Test creating an invoice message"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        # Mock database invoice message
        mock_db_invoice = Mock()
        mock_db_invoice.id = 1
        mock_db_invoice.paypal_invoice_id = 'PAY-123456789'
        mock_db_invoice.invoice_number = 'INV-001'
        mock_db_invoice.status = 'DRAFT'
        mock_db_invoice.preview_data = {'invoice_number': 'INV-001'}
        mock_db_invoice.created_at = None
        
        mock_repo.create_invoice_message.return_value = mock_db_invoice
        
        # Test
        result = service.create_invoice_message(
            user_id=1,
            paypal_invoice_id='PAY-123456789',
            invoice_number='INV-001',
            invoice_data=self.sample_form_data,
            status='DRAFT'
        )
        
        # Assertions
        assert result['id'] == 1
        assert result['paypal_invoice_id'] == 'PAY-123456789'
        assert result['invoice_number'] == 'INV-001'
        assert result['status'] == 'DRAFT'
        assert result['preview_data'] == {'invoice_number': 'INV-001'}
        
        # Verify repository was called
        mock_repo.create_invoice_message.assert_called_once()
    
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_get_pending_invoices(self, mock_repo_class):
        """Test getting pending invoices"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        # Mock database invoice messages
        mock_invoice1 = Mock()
        mock_invoice1.id = 1
        mock_invoice1.paypal_invoice_id = 'PAY-123456789'
        mock_invoice1.invoice_number = 'INV-001'
        mock_invoice1.status = 'draft'
        mock_invoice1.preview_data = {'invoice_number': 'INV-001'}
        mock_invoice1.created_at = None
        
        mock_invoice2 = Mock()
        mock_invoice2.id = 2
        mock_invoice2.paypal_invoice_id = 'PAY-987654321'
        mock_invoice2.invoice_number = 'INV-002'
        mock_invoice2.status = 'sent'
        mock_invoice2.preview_data = {'invoice_number': 'INV-002'}
        mock_invoice2.created_at = None
        
        mock_invoice3 = Mock()
        mock_invoice3.id = 3
        mock_invoice3.paypal_invoice_id = 'PAY-555666777'
        mock_invoice3.invoice_number = 'INV-003'
        mock_invoice3.status = 'paid'
        mock_invoice3.preview_data = {'invoice_number': 'INV-003'}
        mock_invoice3.created_at = None
        
        mock_repo.get_all_invoices.return_value = [mock_invoice1, mock_invoice2, mock_invoice3]
        
        # Test
        result = service.get_pending_invoices(user_id=1)
        
        # Assertions
        assert len(result) == 2  # Only draft and sent, not paid
        assert result[0]['status'] == 'draft'
        assert result[1]['status'] == 'sent'
        
        # Verify repository was called
        mock_repo.get_all_invoices.assert_called_once()
    
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_get_history_invoices(self, mock_repo_class):
        """Test getting history invoices"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        # Mock database invoice messages
        mock_invoice1 = Mock()
        mock_invoice1.id = 1
        mock_invoice1.paypal_invoice_id = 'PAY-123456789'
        mock_invoice1.invoice_number = 'INV-001'
        mock_invoice1.status = 'paid'
        mock_invoice1.preview_data = {'invoice_number': 'INV-001'}
        mock_invoice1.created_at = None
        
        mock_invoice2 = Mock()
        mock_invoice2.id = 2
        mock_invoice2.paypal_invoice_id = 'PAY-987654321'
        mock_invoice2.invoice_number = 'INV-002'
        mock_invoice2.status = 'marked_as_paid'
        mock_invoice2.preview_data = {'invoice_number': 'INV-002'}
        mock_invoice2.created_at = None
        
        mock_invoice3 = Mock()
        mock_invoice3.id = 3
        mock_invoice3.paypal_invoice_id = 'PAY-555666777'
        mock_invoice3.invoice_number = 'INV-003'
        mock_invoice3.status = 'draft'
        mock_invoice3.preview_data = {'invoice_number': 'INV-003'}
        mock_invoice3.created_at = None
        
        mock_repo.get_all_invoices.return_value = [mock_invoice1, mock_invoice2, mock_invoice3]
        
        # Test
        result = service.get_history_invoices(user_id=1)
        
        # Assertions
        assert len(result) == 2  # Only paid and marked_as_paid, not draft
        assert result[0]['status'] == 'paid'
        assert result[1]['status'] == 'marked_as_paid'
        
        # Verify repository was called
        mock_repo.get_all_invoices.assert_called_once()
    
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_update_invoice_status_success(self, mock_repo_class):
        """Test updating invoice status successfully"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        # Mock database invoice message
        mock_invoice = Mock()
        mock_invoice.id = 1
        mock_invoice.paypal_invoice_id = 'PAY-123456789'
        mock_invoice.invoice_number = 'INV-001'
        mock_invoice.status = 'SENT'
        mock_invoice.preview_data = {'invoice_number': 'INV-001'}
        mock_invoice.created_at = None
        
        mock_repo.update_invoice_status.return_value = mock_invoice
        
        # Test
        result = service.update_invoice_status(user_id=1, paypal_invoice_id='PAY-123456789', new_status='SENT')
        
        # Assertions
        assert result['status'] == 'SENT'
        assert result['paypal_invoice_id'] == 'PAY-123456789'
        
        # Verify repository was called
        mock_repo.update_invoice_status.assert_called_once_with(1, 'PAY-123456789', 'SENT')
    
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_update_invoice_status_not_found(self, mock_repo_class):
        """Test updating invoice status when invoice not found"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        mock_repo.update_invoice_status.return_value = None
        
        # Test
        with pytest.raises(ValueError, match="Invoice with PayPal ID PAY-123456789 not found"):
            service.update_invoice_status(user_id=1, paypal_invoice_id='PAY-123456789', new_status='SENT')
    
    @patch('app.service.invoice_service.PayPalAPI')
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_refresh_invoices_success(self, mock_repo_class, mock_paypal_class):
        """Test successful invoice refresh"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        # Mock database invoices
        mock_invoice1 = Mock()
        mock_invoice1.id = 1
        mock_invoice1.paypal_invoice_id = 'PAY-123456789'
        mock_invoice1.invoice_number = 'INV-001'
        mock_invoice1.status = 'DRAFT'
        mock_invoice1.preview_data = {'invoice_number': 'INV-001'}
        mock_invoice1.created_at = None
        
        mock_invoice2 = Mock()
        mock_invoice2.id = 2
        mock_invoice2.paypal_invoice_id = 'PAY-987654321'
        mock_invoice2.invoice_number = 'INV-002'
        mock_invoice2.status = 'SENT'
        mock_invoice2.preview_data = {'invoice_number': 'INV-002'}
        mock_invoice2.created_at = None
        
        mock_invoice3 = Mock()
        mock_invoice3.id = 3
        mock_invoice3.paypal_invoice_id = 'PAY-555666777'
        mock_invoice3.invoice_number = 'INV-003'
        mock_invoice3.status = 'SENT'
        mock_invoice3.preview_data = {'invoice_number': 'INV-003'}
        mock_invoice3.created_at = None
        
        mock_repo.get_all_invoices.return_value = [mock_invoice1, mock_invoice2, mock_invoice3]
        
        # Mock PayPal API responses
        mock_paypal_class.get_invoice_status.side_effect = ['draft', 'paid', 'sent']
        
        # Test
        result = service.refresh_invoices(user_id=1)
        
        # Assertions
        assert result['updated_count'] == 1  # Only INV-002 changed from SENT to paid
        assert len(result['unfinished_invoices']) == 2  # INV-001 (draft) and INV-003 (sent)
        assert len(result['completed_invoices']) == 1  # INV-002 (paid)
        
        # Verify repository calls
        mock_repo.get_all_invoices.assert_called_once()
        mock_repo.update_invoice_status.assert_called_once_with(1, 'PAY-987654321', 'paid')
        
        # Verify PayPal API calls
        assert mock_paypal_class.get_invoice_status.call_count == 3
    
    @patch('app.service.invoice_service.PayPalAPI')
    @patch('app.service.invoice_message_service.InvoiceMessageRepository')
    def test_refresh_invoices_paypal_error(self, mock_repo_class, mock_paypal_class):
        """Test refresh when PayPal API has errors"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Create service with mocked repository
        service = InvoiceMessageService(self.mock_db)
        service.repository = mock_repo
        
        # Mock database invoice
        mock_invoice = Mock()
        mock_invoice.id = 1
        mock_invoice.paypal_invoice_id = 'PAY-123456789'
        mock_invoice.invoice_number = 'INV-001'
        mock_invoice.status = 'SENT'
        mock_invoice.preview_data = {'invoice_number': 'INV-001'}
        mock_invoice.created_at = None
        
        mock_repo.get_all_invoices.return_value = [mock_invoice]
        
        # Mock PayPal API error
        mock_paypal_class.get_invoice_status.side_effect = Exception("PayPal API Error")
        
        # Test
        result = service.refresh_invoices(user_id=1)
        
        # Assertions - should keep current status when PayPal fails
        assert result['updated_count'] == 0
        assert len(result['unfinished_invoices']) == 1  # Keep as SENT
        assert len(result['completed_invoices']) == 0
    
 