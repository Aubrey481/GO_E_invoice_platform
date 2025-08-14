import pytest
from unittest.mock import MagicMock, patch, Mock
from datetime import datetime
from app.data_access.invoice_message_repository import InvoiceMessageRepository
from app.models.invoice_message_model import InvoiceMessage


class TestInvoiceMessageRepository:
    """Test cases for InvoiceMessageRepository class"""

    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session"""
        return MagicMock()

    @pytest.fixture
    def invoice_repository(self, mock_db_session):
        """Create InvoiceMessageRepository instance with mock session"""
        return InvoiceMessageRepository(mock_db_session)

    @pytest.fixture
    def mock_invoice_message(self, sample_invoice_message_data):
        """Create a mock InvoiceMessage object"""
        invoice = MagicMock(spec=InvoiceMessage)
        invoice.id = sample_invoice_message_data["id"]
        invoice.user_id = sample_invoice_message_data["user_id"]
        invoice.paypal_invoice_id = sample_invoice_message_data["paypal_invoice_id"]
        invoice.invoice_number = sample_invoice_message_data["invoice_number"]
        invoice.status = sample_invoice_message_data["status"]
        invoice.invoice_data = sample_invoice_message_data["invoice_data"]
        invoice.preview_data = sample_invoice_message_data["preview_data"]
        invoice.created_at = sample_invoice_message_data["created_at"]
        invoice.updated_at = sample_invoice_message_data["updated_at"]
        invoice.payment_notification_sent = None
        return invoice

    @pytest.fixture
    def sample_invoice_data(self):
        """Sample invoice data for testing"""
        return {
            "invoiceNumber": "INV-001",
            "supplierGivenName": "John",
            "supplierSurname": "Doe",
            "supplierEmail": "john@example.com",
            "customerGivenName": "Jane",
            "customerSurname": "Smith",
            "customerEmail": "jane@example.com",
            "description": "Test Service",
            "quantity": 1,
            "unitPrice": "100.00",
            "gst": "10.00",
            "issueDate": "2024-01-01"
        }

    @pytest.fixture
    def sample_preview_data(self):
        """Sample preview data for testing"""
        return {
            "invoice_number": "INV-001",
            "supplier": "John Doe",
            "customer": "Jane Smith",
            "total": "110.00",
            "subtotal": "100.00",
            "gst": "10.00"
        }

    def test_create_invoice_message_success(self, invoice_repository, mock_db_session, 
                                          sample_invoice_data, sample_preview_data):
        """Test successful invoice message creation"""
        # Setup mock invoice message
        mock_invoice = MagicMock()
        mock_invoice.id = 1
        mock_invoice.user_id = 1
        mock_invoice.paypal_invoice_id = "PAY-123"
        mock_invoice.invoice_number = "INV-001"
        mock_invoice.status = "DRAFT"
        mock_invoice.invoice_data = sample_invoice_data
        mock_invoice.preview_data = sample_preview_data
        
        # Mock the InvoiceMessage constructor to return our mock object
        with patch('app.data_access.invoice_message_repository.InvoiceMessage') as mock_invoice_class:
            mock_invoice_class.return_value = mock_invoice
            
            # Execute method
            result = invoice_repository.create_invoice_message(
                user_id=1,
                paypal_invoice_id="PAY-123",
                invoice_number="INV-001",
                invoice_data=sample_invoice_data,
                preview_data=sample_preview_data,
                status="DRAFT"
            )
            
            # Verify results
            assert result == mock_invoice
            mock_db_session.add.assert_called_once_with(mock_invoice)
            mock_db_session.commit.assert_called_once()
            mock_db_session.refresh.assert_called_once_with(mock_invoice)

    def test_get_invoice_message_by_paypal_id_success(self, invoice_repository, mock_db_session, 
                                                     mock_invoice_message):
        """Test successful invoice message retrieval by PayPal ID"""
        # Setup mock query chain
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_first = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = mock_invoice_message
        
        # Execute method
        result = invoice_repository.get_invoice_message_by_paypal_id(1, "PAY-123")
        
        # Verify results
        assert result == mock_invoice_message
        mock_db_session.query.assert_called_once_with(InvoiceMessage)
        mock_query.filter.assert_called_once()

    def test_get_invoice_message_by_paypal_id_not_found(self, invoice_repository, mock_db_session):
        """Test invoice message retrieval by PayPal ID when not found"""
        # Setup mock query chain returning None
        mock_query = MagicMock()
        mock_filter = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute method
        result = invoice_repository.get_invoice_message_by_paypal_id(1, "PAY-999")
        
        # Verify results
        assert result is None

    def test_get_invoice_message_by_invoice_number_success(self, invoice_repository, mock_db_session, 
                                                          mock_invoice_message):
        """Test successful invoice message retrieval by invoice number"""
        # Setup mock query chain
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_first = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = mock_invoice_message
        
        # Execute method
        result = invoice_repository.get_invoice_message_by_invoice_number(1, "INV-001")
        
        # Verify results
        assert result == mock_invoice_message
        mock_db_session.query.assert_called_once_with(InvoiceMessage)
        mock_query.filter.assert_called_once()

    def test_get_invoice_message_by_invoice_number_not_found(self, invoice_repository, mock_db_session):
        """Test invoice message retrieval by invoice number when not found"""
        # Setup mock query chain returning None
        mock_query = MagicMock()
        mock_filter = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute method
        result = invoice_repository.get_invoice_message_by_invoice_number(1, "INV-999")
        
        # Verify results
        assert result is None

    def test_get_invoices_by_status_success(self, invoice_repository, mock_db_session):
        """Test successful invoice retrieval by status list"""
        # Setup mock invoice messages
        mock_invoice1 = MagicMock()
        mock_invoice1.id = 1
        mock_invoice1.status = "DRAFT"
        
        mock_invoice2 = MagicMock()
        mock_invoice2.id = 2
        mock_invoice2.status = "SENT"
        
        mock_invoices = [mock_invoice1, mock_invoice2]
        
        # Setup mock query chain - filter is called once with multiple conditions
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_order_by = MagicMock()
        mock_all = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.order_by.return_value = mock_order_by
        mock_order_by.all.return_value = mock_invoices
        
        # Execute method
        result = invoice_repository.get_invoices_by_status(1, ["DRAFT", "SENT"])
        
        # Verify results
        assert result == mock_invoices
        assert len(result) == 2
        mock_db_session.query.assert_called_once_with(InvoiceMessage)
        mock_query.filter.assert_called_once()
        mock_filter.order_by.assert_called_once()
        mock_order_by.all.assert_called_once()

    def test_get_invoices_by_status_empty_list(self, invoice_repository, mock_db_session):
        """Test invoice retrieval by status when no invoices match"""
        # Setup mock query chain returning empty list
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_order_by = MagicMock()
        mock_all = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.order_by.return_value = mock_order_by
        mock_order_by.all.return_value = []
        
        # Execute method
        result = invoice_repository.get_invoices_by_status(1, ["PAID"])
        
        # Verify results
        assert result == []
        assert len(result) == 0
        mock_db_session.query.assert_called_once_with(InvoiceMessage)
        mock_query.filter.assert_called_once()
        mock_filter.order_by.assert_called_once()
        mock_order_by.all.assert_called_once()

    def test_update_invoice_status_success(self, invoice_repository, mock_db_session, 
                                         mock_invoice_message):
        """Test successful invoice status update"""
        # Setup mock query chain for get_invoice_message_by_paypal_id
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_first = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = mock_invoice_message
        
        # Execute method
        result = invoice_repository.update_invoice_status(1, "PAY-123", "SENT")
        
        # Verify results
        assert result == mock_invoice_message
        assert mock_invoice_message.status == "SENT"
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once_with(mock_invoice_message)

    def test_update_invoice_status_not_found(self, invoice_repository, mock_db_session):
        """Test invoice status update when invoice not found"""
        # Setup mock query chain returning None
        mock_query = MagicMock()
        mock_filter = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute method
        result = invoice_repository.update_invoice_status(1, "PAY-999", "SENT")
        
        # Verify results
        assert result is None
        mock_db_session.commit.assert_not_called()
        mock_db_session.refresh.assert_not_called()

    def test_get_all_invoices_success(self, invoice_repository, mock_db_session):
        """Test successful retrieval of all invoices for a user"""
        # Setup mock invoice messages
        mock_invoice1 = MagicMock()
        mock_invoice1.id = 1
        mock_invoice1.status = "DRAFT"
        
        mock_invoice2 = MagicMock()
        mock_invoice2.id = 2
        mock_invoice2.status = "SENT"
        
        mock_invoices = [mock_invoice1, mock_invoice2]
        
        # Setup mock query chain
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_order_by = MagicMock()
        mock_all = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.order_by.return_value = mock_order_by
        mock_order_by.all.return_value = mock_invoices
        
        # Execute method
        result = invoice_repository.get_all_invoices(1)
        
        # Verify results
        assert result == mock_invoices
        assert len(result) == 2
        mock_db_session.query.assert_called_once_with(InvoiceMessage)
        mock_query.filter.assert_called_once()

    def test_get_all_invoices_empty(self, invoice_repository, mock_db_session):
        """Test retrieval of all invoices when user has no invoices"""
        # Setup mock query chain returning empty list
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_order_by = MagicMock()
        mock_all = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.order_by.return_value = mock_order_by
        mock_order_by.all.return_value = []
        
        # Execute method
        result = invoice_repository.get_all_invoices(1)
        
        # Verify results
        assert result == []
        assert len(result) == 0

    def test_delete_invoice_message_by_id_success(self, invoice_repository, mock_db_session):
        """Test successful invoice message deletion by ID"""
        # Setup mock invoice message
        mock_invoice = MagicMock()
        mock_invoice.id = 1
        
        # Setup mock query chain
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_first = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = mock_invoice
        
        # Execute method
        result = invoice_repository.delete_invoice_message_by_id(1, 1)
        
        # Verify results
        assert result is True
        mock_db_session.delete.assert_called_once_with(mock_invoice)
        mock_db_session.commit.assert_called_once()

    def test_delete_invoice_message_by_id_not_found(self, invoice_repository, mock_db_session):
        """Test invoice message deletion by ID when not found"""
        # Setup mock query chain returning None
        mock_query = MagicMock()
        mock_filter = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute method
        result = invoice_repository.delete_invoice_message_by_id(1, 999)
        
        # Verify results
        assert result is False
        mock_db_session.delete.assert_not_called()
        mock_db_session.commit.assert_not_called()

    def test_delete_invoice_message_by_paypal_id_success(self, invoice_repository, mock_db_session, 
                                                        mock_invoice_message):
        """Test successful invoice message deletion by PayPal ID"""
        # Setup mock query chain for get_invoice_message_by_paypal_id
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_first = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = mock_invoice_message
        
        # Execute method
        result = invoice_repository.delete_invoice_message_by_paypal_id(1, "PAY-123")
        
        # Verify results
        assert result is True
        mock_db_session.delete.assert_called_once_with(mock_invoice_message)
        mock_db_session.commit.assert_called_once()

    def test_delete_invoice_message_by_paypal_id_not_found(self, invoice_repository, mock_db_session):
        """Test invoice message deletion by PayPal ID when not found"""
        # Setup mock query chain returning None
        mock_query = MagicMock()
        mock_filter = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Execute method
        result = invoice_repository.delete_invoice_message_by_paypal_id(1, "PAY-999")
        
        # Verify results
        assert result is False
        mock_db_session.delete.assert_not_called()
        mock_db_session.commit.assert_not_called()

    def test_delete_multiple_invoices_by_ids_success(self, invoice_repository, mock_db_session):
        """Test successful deletion of multiple invoices by IDs"""
        # Setup mock invoice messages
        mock_invoice1 = MagicMock()
        mock_invoice1.id = 1
        
        mock_invoice2 = MagicMock()
        mock_invoice2.id = 2
        
        # Setup mock query chain for first invoice
        mock_query1 = MagicMock()
        mock_filter1 = MagicMock()
        mock_first1 = MagicMock()
        
        # Setup mock query chain for second invoice
        mock_query2 = MagicMock()
        mock_filter2 = MagicMock()
        mock_first2 = MagicMock()
        
        # First call returns invoice1, second call returns invoice2
        mock_db_session.query.side_effect = [mock_query1, mock_query2]
        mock_query1.filter.return_value = mock_filter1
        mock_filter1.first.return_value = mock_invoice1
        mock_query2.filter.return_value = mock_filter2
        mock_filter2.first.return_value = mock_invoice2
        
        # Execute method
        result = invoice_repository.delete_multiple_invoices_by_ids(1, [1, 2])
        
        # Verify results
        assert result["deleted_count"] == 2
        assert result["not_found_ids"] == []
        assert mock_db_session.delete.call_count == 2
        mock_db_session.commit.assert_called_once()

    def test_delete_multiple_invoices_by_ids_partial_success(self, invoice_repository, mock_db_session):
        """Test deletion of multiple invoices with some not found"""
        # Setup mock invoice message for first ID
        mock_invoice = MagicMock()
        mock_invoice.id = 1
        
        # Setup mock query chain for first invoice (found)
        mock_query1 = MagicMock()
        mock_filter1 = MagicMock()
        mock_first1 = MagicMock()
        
        # Setup mock query chain for second invoice (not found)
        mock_query2 = MagicMock()
        mock_filter2 = MagicMock()
        mock_first2 = MagicMock()
        
        # First call returns invoice, second call returns None
        mock_db_session.query.side_effect = [mock_query1, mock_query2]
        mock_query1.filter.return_value = mock_filter1
        mock_filter1.first.return_value = mock_invoice
        mock_query2.filter.return_value = mock_filter2
        mock_filter2.first.return_value = None
        
        # Execute method
        result = invoice_repository.delete_multiple_invoices_by_ids(1, [1, 999])
        
        # Verify results
        assert result["deleted_count"] == 1
        assert result["not_found_ids"] == [999]
        assert mock_db_session.delete.call_count == 1
        mock_db_session.commit.assert_called_once()

    def test_delete_multiple_invoices_by_ids_none_found(self, invoice_repository, mock_db_session):
        """Test deletion of multiple invoices when none are found"""
        # Setup mock query chains returning None for both
        mock_query1 = MagicMock()
        mock_filter1 = MagicMock()
        mock_first1 = MagicMock()
        
        mock_query2 = MagicMock()
        mock_filter2 = MagicMock()
        mock_first2 = MagicMock()
        
        mock_db_session.query.side_effect = [mock_query1, mock_query2]
        mock_query1.filter.return_value = mock_filter1
        mock_filter1.first.return_value = None
        mock_query2.filter.return_value = mock_filter2
        mock_filter2.first.return_value = None
        
        # Execute method
        result = invoice_repository.delete_multiple_invoices_by_ids(1, [999, 998])
        
        # Verify results
        assert result["deleted_count"] == 0
        assert result["not_found_ids"] == [999, 998]
        assert mock_db_session.delete.call_count == 0
        mock_db_session.commit.assert_called_once()

    def test_update_payment_notification_sent_success(self, invoice_repository, mock_db_session):
        """Test successful update of payment notification sent timestamp"""
        # Setup mock invoice message
        mock_invoice = MagicMock()
        mock_invoice.id = 1
        mock_invoice.payment_notification_sent = None
        
        # Setup mock query chain
        mock_query = MagicMock()
        mock_filter = MagicMock()
        mock_first = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = mock_invoice
        
        # Create notification time
        notification_time = datetime.now()
        
        # Execute method
        result = invoice_repository.update_payment_notification_sent(1, notification_time)
        
        # Verify results
        assert result is True
        assert mock_invoice.payment_notification_sent == notification_time
        mock_db_session.commit.assert_called_once()

    def test_update_payment_notification_sent_not_found(self, invoice_repository, mock_db_session):
        """Test update of payment notification sent when invoice not found"""
        # Setup mock query chain returning None
        mock_query = MagicMock()
        mock_filter = MagicMock()
        
        mock_db_session.query.return_value = mock_query
        mock_query.filter.return_value = mock_filter
        mock_filter.first.return_value = None
        
        # Create notification time
        notification_time = datetime.now()
        
        # Execute method
        result = invoice_repository.update_payment_notification_sent(999, notification_time)
        
        # Verify results
        assert result is False
        mock_db_session.commit.assert_not_called()

    def test_repository_initialization(self, mock_db_session):
        """Test that repository is properly initialized with database session"""
        repository = InvoiceMessageRepository(mock_db_session)
        assert repository.db == mock_db_session
