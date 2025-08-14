import pytest
import json
from unittest.mock import patch, MagicMock
from flask import Flask
from app.controller.invoice_controller import invoice_bp
from app.database import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.user_model import User
from app.models.invoice_message_model import InvoiceMessage
from app.utils.jwt_utils import create_access_token


import pytest

@pytest.mark.integration
@pytest.mark.api
class TestInvoiceControllerIntegration:
    """Integration tests for Invoice Controller with real database operations"""
    
    @pytest.fixture(scope="class")
    def app(self):
        """Create Flask app for integration testing"""
        app = Flask(__name__)
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.register_blueprint(invoice_bp)
        return app
    
    @pytest.fixture(scope="class")
    def test_engine(self):
        """Create test database engine"""
        # Use in-memory SQLite for testing
        test_database_url = "sqlite:///:memory:"
        engine = create_engine(test_database_url, connect_args={"check_same_thread": False})
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        yield engine
        
        # Clean up
        Base.metadata.drop_all(bind=engine)
    
    @pytest.fixture(scope="function")
    def test_session(self, test_engine):
        """Create test database session"""
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        session = TestingSessionLocal()
        
        yield session
        
        # Rollback any pending transactions
        session.rollback()
        session.close()
    
    @pytest.fixture(scope="function")
    def test_user(self, test_session):
        """Create a test user in the database"""
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_password_123",
            notification_email="test@example.com"
        )
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        yield user
        
        # Clean up
        test_session.delete(user)
        test_session.commit()
    
    @pytest.fixture(scope="function")
    def test_invoice_message(self, test_session, test_user):
        """Create a test invoice message in the database"""
        invoice = InvoiceMessage(
            user_id=test_user.id,
            paypal_invoice_id="PAY-123",
            invoice_number="INV-001",
            status="DRAFT",
            invoice_data={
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
            },
            preview_data={
                "invoice_number": "INV-001",
                "supplier": "John Doe",
                "customer": "Jane Smith",
                "total": "110.00",
                "subtotal": "100.00",
                "gst": "10.00"
            }
        )
        test_session.add(invoice)
        test_session.commit()
        test_session.refresh(invoice)
        
        yield invoice
        
        # Clean up
        test_session.delete(invoice)
        test_session.commit()
    
    @pytest.fixture(scope="function")
    def auth_token(self, test_user):
        """Create authentication token for testing"""
        return create_access_token(data={"user_id": test_user.id, "sub": test_user.email})
    
    @pytest.fixture(scope="function")
    def client(self, app, test_engine, test_session):
        """Create test client with database session"""
        # Mock the database session to use our test session
        with patch('app.controller.invoice_controller.get_current_session') as mock_session:
            mock_session.return_value = test_session
            
            with app.test_client() as client:
                yield client
    
    def test_create_draft_invoice_integration(self, client, test_user, auth_token, test_session):
        """Test complete draft invoice creation flow with database"""
        # Mock PayPal API service
        with patch('app.service.invoice_service.InvoiceService.create_draft_invoice_with_storage') as mock_service:
            mock_service.return_value = {
                "paypal_invoice_id": "PAY-456",
                "invoice_number": "INV-002",
                "status": "DRAFT"
            }
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.post(
                    '/generate',
                    headers={'Authorization': f'Bearer {auth_token}'},
                    json={
                        "invoiceNumber": "INV-002",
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
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert data['message'] == 'Draft invoice created successfully'
                assert 'data' in data
                
                # Verify service was called
                mock_service.assert_called_once()
    
    def test_export_invoice_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test complete invoice export flow with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            mock_service.get_invoice_message_by_invoice_number.return_value = {
                'invoice_data': test_invoice_message.invoice_data,
                'paypal_invoice_id': test_invoice_message.paypal_invoice_id,
                'invoice_number': test_invoice_message.invoice_number,
                'created_at': '2024-01-01T10:00:00'
            }
            
            # Mock the export service
            with patch('app.controller.invoice_controller.InvoiceService.export_from_form_data') as mock_export:
                mock_export.return_value = b"PDF_CONTENT_HERE"
                
                # Mock g context for authentication
                with patch('flask.g') as mock_g:
                    mock_g.user_id = test_user.id
                    
                    # Make request
                    response = client.post(
                        '/export',
                        headers={'Authorization': f'Bearer {auth_token}'},
                        json={
                            'invoiceNumber': 'INV-001',
                            'format': 'pdf'
                        }
                    )
                    
                    # Assert response
                    assert response.status_code == 200
                    assert response.mimetype == 'application/pdf'
                    assert 'Content-Disposition' in response.headers
                    assert 'invoice_INV-001.pdf' in response.headers['Content-Disposition']
                    
                    # Verify service calls
                    mock_service.get_invoice_message_by_invoice_number.assert_called_once()
                    mock_export.assert_called_once()
    
    def test_preview_invoice_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test complete invoice preview flow with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            mock_service.get_invoice_message_by_invoice_number.return_value = {
                'invoice_data': test_invoice_message.invoice_data,
                'preview_data': test_invoice_message.invoice_data,
                'paypal_invoice_id': test_invoice_message.paypal_invoice_id,
                'invoice_number': test_invoice_message.invoice_number,
                'created_at': '2024-01-01T10:00:00'
            }
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.post(
                    '/preview',
                    headers={'Authorization': f'Bearer {auth_token}'},
                    json={'invoiceNumber': 'INV-001'}
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert 'preview' in data
                
                # Verify service was called
                mock_service.get_invoice_message_by_invoice_number.assert_called_once()
    
    def test_validate_invoice_integration(self, client, test_user, auth_token):
        """Test invoice validation with authentication"""
        # Test valid invoice data
        response = client.post(
            '/validate',
            headers={'Authorization': f'Bearer {auth_token}'},
            json={
                "invoiceNumber": "INV-003",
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
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['errors'] == []
        
        # Test invalid invoice data
        response = client.post(
            '/validate',
            headers={'Authorization': f'Bearer {auth_token}'},
            json={
                "invoiceNumber": "",  # Invalid: empty invoice number
                "supplierEmail": "invalid-email",  # Invalid email format
                "quantity": -1  # Invalid: negative quantity
            }
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is False
        assert len(data['errors']) > 0
    
    def test_get_pending_invoices_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test getting pending invoices with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            mock_service.get_pending_invoices.return_value = [test_invoice_message.invoice_data]
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.get(
                    '/pending',
                    headers={'Authorization': f'Bearer {auth_token}'}
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert 'data' in data
                
                # Verify service was called
                mock_service.get_pending_invoices.assert_called_once_with(test_user.id)
    
    def test_get_history_invoices_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test getting history invoices with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            mock_service.get_history_invoices.return_value = [test_invoice_message.invoice_data]
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.get(
                    '/history',
                    headers={'Authorization': f'Bearer {auth_token}'}
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert 'data' in data
                
                # Verify service was called
                mock_service.get_history_invoices.assert_called_once_with(test_user.id)
    
    def test_update_invoice_status_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test updating invoice status with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            updated_invoice = test_invoice_message.invoice_data.copy()
            updated_invoice['status'] = 'SENT'
            mock_service.update_invoice_status.return_value = updated_invoice
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.put(
                    f'/status/{test_invoice_message.paypal_invoice_id}',
                    headers={'Authorization': f'Bearer {auth_token}'},
                    json={'status': 'SENT'}
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert data['message'] == 'Invoice status updated to SENT'
                assert 'data' in data
                
                # Verify service was called
                mock_service.update_invoice_status.assert_called_once_with(
                    test_user.id, 
                    test_invoice_message.paypal_invoice_id, 
                    'SENT'
                )
    
    def test_refresh_invoices_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test refreshing invoices with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            mock_service.refresh_invoices.return_value = {"updated_count": 2}
            mock_service.get_pending_invoices.return_value = [test_invoice_message.invoice_data]
            mock_service.get_history_invoices.return_value = []
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.get(
                    '/refresh',
                    headers={'Authorization': f'Bearer {auth_token}'}
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert data['message'] == 'Refreshed 2 invoices'
                assert 'data' in data
                assert 'pending' in data['data']
                assert 'history' in data['data']
                
                # Verify service calls
                mock_service.refresh_invoices.assert_called_once_with(test_user.id)
                mock_service.get_pending_invoices.assert_called_once_with(test_user.id)
                mock_service.get_history_invoices.assert_called_once_with(test_user.id)
    
    def test_send_invoice_integration(self, client, test_user, auth_token, test_session, test_invoice_message):
        """Test sending invoice with database"""
        # Mock the invoice message service
        with patch('app.controller.invoice_controller.InvoiceMessageService') as mock_service_class:
            mock_service = MagicMock()
            mock_service_class.return_value = mock_service
            
            mock_service.send_invoice.return_value = {
                "status": "SENT",
                "sent_at": "2024-01-01T10:00:00"
            }
            
            # Mock g context for authentication
            with patch('flask.g') as mock_g:
                mock_g.user_id = test_user.id
                
                # Make request
                response = client.post(
                    f'/send/{test_invoice_message.paypal_invoice_id}',
                    headers={'Authorization': f'Bearer {auth_token}'},
                    json={'send_to_recipient': True, 'send_to_invoicer': False}
                )
                
                # Assert response
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['status'] == 'SENT'
                assert 'sent_at' in data
                
                # Verify service was called
                mock_service.send_invoice.assert_called_once_with(
                    test_user.id,
                    test_invoice_message.paypal_invoice_id
                )
    
    def test_auto_refresh_endpoints_integration(self, client, test_user, auth_token):
        """Test auto-refresh endpoints integration"""
        # Mock g context for authentication
        with patch('flask.g') as mock_g:
            mock_g.user_id = test_user.id
            
            # Test start auto-refresh
            with patch('app.controller.invoice_controller.auto_refresh_service.start_auto_refresh') as mock_start:
                mock_start.return_value = {"status": "started", "interval": 300}
                
                response = client.post(
                    '/auto-refresh/start',
                    headers={'Authorization': f'Bearer {auth_token}'},
                    json={'interval': 300}
                )
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['status'] == 'started'
                mock_start.assert_called_once()
            
            # Test stop auto-refresh
            with patch('app.controller.invoice_controller.auto_refresh_service.stop_auto_refresh') as mock_stop:
                mock_stop.return_value = {"status": "stopped"}
                
                response = client.post(
                    '/auto-refresh/stop',
                    headers={'Authorization': f'Bearer {auth_token}'}
                )
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['status'] == 'stopped'
                mock_stop.assert_called_once()
            
            # Test get auto-refresh status
            with patch('app.controller.invoice_controller.auto_refresh_service.get_status') as mock_status:
                mock_status.return_value = {"running": True, "interval": 300}
                
                response = client.get(
                    '/auto-refresh/status',
                    headers={'Authorization': f'Bearer {auth_token}'}
                )
                
                assert response.status_code == 200
                data = json.loads(response.data)
                assert data['success'] is True
                assert data['data']['running'] is True
                mock_status.assert_called_once()
    
    def test_test_email_integration(self, client, test_user, auth_token, test_session):
        """Test test email endpoint integration"""
        # Mock the user repository
        with patch('app.controller.invoice_controller.UserRepository') as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo
            
            mock_user = MagicMock()
            mock_user.username = "testuser"
            mock_repo.find_by_id.return_value = mock_user
            
            # Mock the email service
            with patch('app.controller.invoice_controller.email_service.send_test_email') as mock_email:
                mock_email.return_value = True
                
                # Mock g context for authentication
                with patch('flask.g') as mock_g:
                    mock_g.user_id = test_user.id
                    
                    # Make request
                    response = client.post(
                        '/test-email',
                        headers={'Authorization': f'Bearer {auth_token}'},
                        json={'notification_email': 'test@example.com'}
                    )
                    
                    # Assert response
                    assert response.status_code == 200
                    data = json.loads(response.data)
                    assert data['success'] is True
                    assert data['message'] == 'Test email sent successfully'
                    
                    # Verify service calls
                    mock_repo.find_by_id.assert_called_once_with(test_user.id)
                    mock_email.assert_called_once()
    
    def test_error_handling_integration(self, client, test_user, auth_token):
        """Test error handling in integration scenarios"""
        # Mock g context for authentication
        with patch('flask.g') as mock_g:
            mock_g.user_id = test_user.id
            
            # Test missing invoice number
            response = client.post(
                '/export',
                headers={'Authorization': f'Bearer {auth_token}'},
                json={}  # Missing invoice number
            )
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert 'error' in data
            assert 'Missing invoice number' in data['error']
            
            # Test invalid format
            response = client.post(
                '/export',
                headers={'Authorization': f'Bearer {auth_token}'},
                json={'invoiceNumber': 'INV-001', 'format': 'invalid'}
            )
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert 'error' in data
            assert 'Invalid format' in data['error']
            
            # Test invalid status
            response = client.put(
                '/status/PAY-123',
                headers={'Authorization': f'Bearer {auth_token}'},
                json={'status': 'INVALID_STATUS'}
            )
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert 'error' in data
            assert 'Invalid status' in data['error']
    
    def test_authentication_required_integration(self, client):
        """Test that authentication is required for protected endpoints"""
        # Test without authentication token
        response = client.post('/generate', json={})
        assert response.status_code == 401
        
        response = client.get('/pending')
        assert response.status_code == 401
        
        response = client.get('/history')
        assert response.status_code == 401
        
        response = client.put('/status/PAY-123', json={'status': 'SENT'})
        assert response.status_code == 401
        
        # Test with invalid token
        response = client.post(
            '/generate',
            headers={'Authorization': 'Bearer invalid_token'},
            json={}
        )
        assert response.status_code == 401
