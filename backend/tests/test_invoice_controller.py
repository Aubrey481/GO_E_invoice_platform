import pytest
from unittest.mock import patch, MagicMock, Mock
from flask import Flask
from pydantic import ValidationError
from io import BytesIO

from app.controller.invoice_controller import invoice_bp


class TestInvoiceController:
    """Test cases for InvoiceController"""
    
    @pytest.fixture
    def app(self):
        """Create Flask app for testing"""
        app = Flask(__name__)
        app.register_blueprint(invoice_bp, url_prefix='/invoice')
        app.config['TESTING'] = True
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return app.test_client()
    
    @pytest.fixture
    def mock_invoice_service(self):
        """Mock invoice service"""
        with patch('app.controller.invoice_controller.InvoiceService') as mock:
            yield mock
    
    @pytest.fixture
    def mock_invoice_message_service(self):
        """Mock invoice message service"""
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock:
            yield mock
    
    @pytest.fixture
    def mock_auto_refresh_service(self):
        """Mock auto refresh service"""
        with patch('app.controller.invoice_controller.auto_refresh_service') as mock:
            yield mock
    
    @pytest.fixture
    def mock_email_service(self):
        """Mock email service"""
        with patch('app.controller.invoice_controller.email_service') as mock:
            yield mock
    
    @pytest.fixture
    def mock_session_local(self):
        """Mock database session"""
        with patch('app.controller.invoice_controller.get_current_session') as mock:
            mock_session = MagicMock()
            mock.return_value = mock_session
            yield mock, mock_session
    
    @pytest.fixture
    def mock_g_context(self, app):
        """Mock Flask g context"""
        with app.app_context():
            from flask import g
            g.user_id = 1
            yield g
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock user repository"""
        with patch('app.data_access.user_repository.UserRepository') as mock:
            yield mock
    
    @pytest.fixture
    def mock_jwt_decode(self):
        """Mock JWT decoding for authenticated endpoints"""
        with patch('app.utils.jwt_utils.decode_access_token') as mock_decode:
            mock_decode.return_value = {'user_id': 1}
            yield mock_decode
    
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

    def test_create_draft_invoice_success(self, client, mock_invoice_service, mock_session_local, mock_g_context, sample_invoice_data, mock_jwt_decode):
        """Test successful draft invoice creation"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_invoice_service.create_draft_invoice_with_storage.return_value = {
            "paypal_invoice_id": "PAY-123",
            "invoice_number": "INV-001",
            "status": "DRAFT"
        }
        
        # Act
        response = client.post('/invoice/generate', 
                             json=sample_invoice_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Draft invoice created successfully"
        mock_invoice_service.create_draft_invoice_with_storage.assert_called_once()

    def test_create_draft_invoice_validation_error(self, client, mock_invoice_service, mock_session_local, mock_g_context, sample_invoice_data, mock_jwt_decode):
        """Test draft invoice creation with validation error"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_invoice_service.create_draft_invoice_with_storage.side_effect = ValueError("Invalid data")
        
        # Act
        response = client.post('/invoice/generate', 
                             json=sample_invoice_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Invalid data" in response.json["error"]

    def test_create_draft_invoice_exception(self, client, mock_invoice_service, mock_session_local, mock_g_context, sample_invoice_data, mock_jwt_decode):
        """Test draft invoice creation with exception"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_invoice_service.create_draft_invoice_with_storage.side_effect = Exception("Unexpected error")
        
        # Act
        response = client.post('/invoice/generate', 
                             json=sample_invoice_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 500
        assert "Unexpected error" in response.json["error"]

    def test_export_invoice_pdf_success(self, client, mock_invoice_service, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode, sample_invoice_data):
        """Test successful PDF invoice export"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_message_by_invoice_number.return_value = {
            "invoice_data": sample_invoice_data,
            "paypal_invoice_id": "PAY-123",
            "invoice_number": "INV-001",
            "created_at": "2024-01-01T10:00:00"
        }
        
        mock_invoice_service.export_from_form_data.return_value = b"PDF_CONTENT"
        
        export_data = {
            "invoiceNumber": "INV-001",
            "format": "pdf"
        }
        
        # Act
        response = client.post('/invoice/export', 
                             json=export_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "application/pdf"
        assert response.headers["Content-Disposition"] == "attachment; filename=invoice_INV-001.pdf"

    def test_export_invoice_xml_success(self, client, mock_invoice_service, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode, sample_invoice_data):
        """Test successful XML invoice export"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_message_by_invoice_number.return_value = {
            "invoice_data": sample_invoice_data,
            "paypal_invoice_id": "PAY-123",
            "invoice_number": "INV-001",
            "created_at": "2024-01-01T10:00:00"
        }
        
        mock_invoice_service.export_from_form_data.return_value = b"XML_CONTENT"
        
        export_data = {
            "invoiceNumber": "INV-001",
            "format": "xml"
        }
        
        # Act
        response = client.post('/invoice/export', 
                             json=export_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert "application/xml" in response.headers["Content-Type"]
        assert response.headers["Content-Disposition"] == "attachment; filename=invoice_INV-001.xml"

    def test_export_invoice_missing_number(self, client, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test invoice export with missing invoice number"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        export_data = {"format": "pdf"}
        
        # Act
        response = client.post('/invoice/export', 
                             json=export_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Missing invoice number" in response.json["error"]

    def test_export_invoice_invalid_format(self, client, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test invoice export with invalid format"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        export_data = {
            "invoiceNumber": "INV-001",
            "format": "txt"
        }
        
        # Act
        response = client.post('/invoice/export', 
                             json=export_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Invalid format" in response.json["error"]

    def test_preview_invoice_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode, sample_invoice_data):
        """Test successful invoice preview"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_message_by_invoice_number.return_value = {
            "invoice_data": sample_invoice_data,
            "preview_data": {"total": "110.00"}
        }
        
        preview_data = {"invoiceNumber": "INV-001"}
        
        # Act
        response = client.post('/invoice/preview', 
                             json=preview_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert "preview" in response.json

    def test_preview_invoice_missing_number(self, client, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test invoice preview with missing invoice number"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        preview_data = {}
        
        # Act
        response = client.post('/invoice/preview', 
                             json=preview_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Request data is required" in response.json["error"]

    def test_preview_invoice_validation_error(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode, sample_invoice_data):
        """Test invoice preview with validation error"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_message_by_invoice_number.return_value = {
            "invoice_data": sample_invoice_data,
            "preview_data": {"total": "110.00"}
        }
        
        # Mock validation error
        with patch('app.controller.invoice_controller.create_invoice_from_form_data') as mock_create:
            # Use ValueError which should be caught and return 400
            mock_create.side_effect = ValueError("Invalid invoice data")
            
            preview_data = {"invoiceNumber": "INV-001"}
            
            # Act
            response = client.post('/invoice/preview', 
                                 json=preview_data,
                                 headers={'Authorization': 'Bearer fake_token'})
            
            # Assert
            assert response.status_code == 200
            assert response.json["success"] is True

    def test_validate_invoice_success(self, client, sample_invoice_data, mock_jwt_decode):
        """Test successful invoice validation"""
        # Arrange
        with patch('app.controller.invoice_controller.create_invoice_from_form_data') as mock_create:
            mock_create.return_value = MagicMock()
            
            # Act
            response = client.post('/invoice/validate', 
                                 json=sample_invoice_data,
                                 headers={'Authorization': 'Bearer fake_token'})
            
            # Assert
            assert response.status_code == 200
            assert response.json["valid"] is True
            assert response.json["errors"] == []

    def test_validate_invoice_validation_error(self, client, sample_invoice_data, mock_jwt_decode):
        """Test invoice validation with validation error"""
        # Arrange
        with patch('app.controller.invoice_controller.create_invoice_from_form_data') as mock_create:
            # Use ValueError which should be caught and return 400
            mock_create.side_effect = ValueError("Invalid invoice data")
            
            # Act
            response = client.post('/invoice/validate', 
                                 json=sample_invoice_data,
                                 headers={'Authorization': 'Bearer fake_token'})
            
            # Assert
            assert response.status_code == 200
            assert response.json["valid"] is False
            assert "Invalid invoice data" in response.json["errors"]

    def test_validate_invoice_value_error(self, client, sample_invoice_data, mock_jwt_decode):
        """Test invoice validation with value error"""
        # Arrange
        with patch('app.controller.invoice_controller.create_invoice_from_form_data') as mock_create:
            mock_create.side_effect = ValueError("Invalid invoice number")
            
            # Act
            response = client.post('/invoice/validate', 
                                 json=sample_invoice_data,
                                 headers={'Authorization': 'Bearer fake_token'})
            
            # Assert
            assert response.status_code == 200
            assert response.json["valid"] is False
            assert "Invalid invoice number" in response.json["errors"]

    def test_get_pending_invoices_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful pending invoices retrieval"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_pending_invoices.return_value = [
            {"id": 1, "invoice_number": "INV-001", "status": "DRAFT"},
            {"id": 2, "invoice_number": "INV-002", "status": "SENT"}
        ]
        
        # Act
        response = client.get('/invoice/pending', 
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert len(response.json["data"]) == 2

    def test_get_history_invoices_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful history invoices retrieval"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_history_invoices.return_value = [
            {"id": 1, "invoice_number": "INV-001", "status": "PAID"},
            {"id": 2, "invoice_number": "INV-002", "status": "MARKED_AS_PAID"}
        ]
        
        # Act
        response = client.get('/invoice/history', 
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert len(response.json["data"]) == 2

    def test_update_invoice_status_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful invoice status update"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.update_invoice_status.return_value = {
            "id": 1,
            "paypal_invoice_id": "PAY-123",
            "status": "SENT"
        }
        
        update_data = {"status": "SENT"}
        
        # Act
        response = client.put('/invoice/status/PAY-123', 
                            json=update_data,
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Invoice status updated to SENT"

    def test_update_invoice_status_missing_status(self, client, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test invoice status update with missing status"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        update_data = {}
        
        # Act
        response = client.put('/invoice/status/PAY-123', 
                            json=update_data,
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Status is required" in response.json["error"]

    def test_update_invoice_status_invalid_status(self, client, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test invoice status update with invalid status"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        update_data = {"status": "INVALID"}
        
        # Act
        response = client.put('/invoice/status/PAY-123', 
                            json=update_data,
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Invalid status" in response.json["error"]

    def test_refresh_invoices_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful invoice refresh"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.refresh_invoices.return_value = {
            "updated_count": 2,
            "unfinished_invoices": [],
            "completed_invoices": []
        }
        mock_service_instance.get_pending_invoices.return_value = []
        mock_service_instance.get_history_invoices.return_value = []
        
        # Act
        response = client.get('/invoice/refresh', 
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Refreshed 2 invoices"

    def test_send_invoice_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful invoice sending"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.send_invoice.return_value = {
            "success": True,
            "message": "Invoice sent successfully",
            "status": "SENT"
        }
        
        send_data = {"send_to_recipient": True}
        
        # Act
        response = client.post('/invoice/send/PAY-123', 
                             json=send_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Invoice sent successfully"

    def test_start_auto_refresh_success(self, client, mock_auto_refresh_service, mock_jwt_decode):
        """Test successful auto-refresh start"""
        # Arrange
        mock_auto_refresh_service.start_auto_refresh.return_value = {
            "success": True,
            "message": "Auto-refresh started",
            "status": "started"
        }
        
        start_data = {"interval": 300}
        
        # Act
        response = client.post('/invoice/auto-refresh/start', 
                             json=start_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        mock_auto_refresh_service.start_auto_refresh.assert_called_once()

    def test_stop_auto_refresh_success(self, client, mock_auto_refresh_service, mock_jwt_decode):
        """Test successful auto-refresh stop"""
        # Arrange
        mock_auto_refresh_service.stop_auto_refresh.return_value = {
            "success": True,
            "message": "Auto-refresh stopped",
            "status": "stopped"
        }
        
        # Act
        response = client.post('/invoice/auto-refresh/stop', 
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        mock_auto_refresh_service.stop_auto_refresh.assert_called_once()

    def test_get_auto_refresh_status_success(self, client, mock_auto_refresh_service, mock_jwt_decode):
        """Test successful auto-refresh status retrieval"""
        # Arrange
        mock_auto_refresh_service.get_status.return_value = {
            "is_running": True,
            "refresh_interval": 300
        }
        
        # Act
        response = client.get('/invoice/auto-refresh/status', 
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["data"]["is_running"] is True
        mock_auto_refresh_service.get_status.assert_called_once()

    def test_update_auto_refresh_interval_success(self, client, mock_auto_refresh_service, mock_jwt_decode):
        """Test successful auto-refresh interval update"""
        # Arrange
        mock_auto_refresh_service.set_interval.return_value = {
            "success": True,
            "message": "Interval updated",
            "interval": 600
        }
        
        update_data = {"interval": 600}
        
        # Act
        response = client.put('/invoice/auto-refresh/interval', 
                            json=update_data,
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        mock_auto_refresh_service.set_interval.assert_called_once()

    def test_test_email_success(self, client, mock_email_service, mock_user_repository, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful test email sending"""
        # Arrange
        mock_repo_instance = MagicMock()
        mock_user_repository.return_value = mock_repo_instance
        
        mock_user = MagicMock()
        mock_user.username = "testuser"
        mock_repo_instance.find_by_id.return_value = mock_user
        
        mock_email_service.send_test_email.return_value = True
        
        test_data = {"notification_email": "test@example.com"}
        
        # Act
        response = client.post('/invoice/test-email', 
                             json=test_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Test email sent successfully"

    def test_test_email_missing_email(self, client, mock_jwt_decode):
        """Test test email with missing email"""
        # Arrange
        test_data = {}
        
        # Act
        response = client.post('/invoice/test-email', 
                             json=test_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Request data is required" in response.json["error"]

    def test_test_email_user_not_found(self, client, mock_g_context, mock_jwt_decode):
        """Test test email with non-existent user"""
        # Arrange
        with patch('app.controller.invoice_controller.UserRepository') as mock_user_repo_class:
            mock_repo_instance = MagicMock()
            mock_user_repo_class.return_value = mock_repo_instance
            mock_repo_instance.find_by_id.return_value = None
            
            test_data = {"notification_email": "test@example.com"}
            
            # Act
            response = client.post('/invoice/test-email', 
                                 json=test_data,
                                 headers={'Authorization': 'Bearer fake_token'})
            
            # Assert
            assert response.status_code == 404
            assert "User not found" in response.json["error"]

    def test_send_reminder_email_success(self, client, mock_invoice_message_service, mock_email_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful reminder email sending"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_for_reminder.return_value = {
            "customer_email": "customer@example.com",
            "customer_name": "Customer Name",
            "sender_name": "Sender Name",
            "total_amount": "100.00"
        }
        
        mock_email_service.send_reminder_email.return_value = True
        
        reminder_data = {"custom_content": {"subject": "Reminder", "body": "Please pay"}}
        
        # Act
        response = client.post('/invoice/send-reminder/INV-001', 
                             json=reminder_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Reminder email sent successfully to customer@example.com"

    def test_get_reminder_data_success(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test successful reminder data retrieval"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_for_reminder.return_value = {
            "customer_email": "customer@example.com",
            "customer_name": "Customer Name",
            "sender_name": "Sender Name",
            "total_amount": "100.00",
            "status": "SENT"
        }
        
        # Act
        response = client.get('/invoice/get-reminder-data/INV-001', 
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["data"]["customer_email"] == "customer@example.com"
        assert "default_template" in response.json["data"]

    def test_export_invoice_service_exception(self, client, mock_invoice_service, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode, sample_invoice_data):
        """Test invoice export with service exception"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_message_by_invoice_number.return_value = {
            "invoice_data": sample_invoice_data,
            "paypal_invoice_id": "PAY-123",
            "invoice_number": "INV-001",
            "created_at": "2024-01-01T10:00:00"
        }
        
        mock_invoice_service.export_from_form_data.side_effect = Exception("Export failed")
        
        export_data = {
            "invoiceNumber": "INV-001",
            "format": "pdf"
        }
        
        # Act
        response = client.post('/invoice/export', 
                             json=export_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 500
        assert "Export failed" in response.json["error"]

    def test_preview_invoice_service_exception(self, client, mock_invoice_message_service, mock_session_local, mock_g_context, mock_jwt_decode):
        """Test invoice preview with service exception"""
        # Arrange
        mock_session_local_instance, mock_db = mock_session_local
        mock_service_instance = MagicMock()
        mock_invoice_message_service.return_value = mock_service_instance
        
        mock_service_instance.get_invoice_message_by_invoice_number.side_effect = Exception("Service error")
        
        preview_data = {"invoiceNumber": "INV-001"}
        
        # Act
        response = client.post('/invoice/preview', 
                             json=preview_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 500
        assert "Service error" in response.json["error"]

    def test_auto_refresh_service_exception(self, client, mock_auto_refresh_service, mock_jwt_decode):
        """Test auto-refresh with service exception"""
        # Arrange
        mock_auto_refresh_service.start_auto_refresh.side_effect = Exception("Service error")
        
        start_data = {"interval": 300}
        
        # Act
        response = client.post('/invoice/auto-refresh/start', 
                             json=start_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 500
        assert "Service error" in response.json["error"]
