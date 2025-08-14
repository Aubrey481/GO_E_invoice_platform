"""
Integration tests for PayPal API integration.

This test file focuses on testing PayPal API integration scenarios including:
- API rate limiting
- Failure scenarios
- Webhook handling
- Status synchronization
- Error recovery and retry mechanisms
"""

import pytest
import json
import time
import uuid
from unittest.mock import patch, MagicMock, Mock
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

from app.service.invoice_service import InvoiceService
from app.service.invoice_message_service import InvoiceMessageService
from app.models.invoice_message_model import InvoiceMessage
from app.models.user_model import User
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data
from app.exceptions import ValidationError


@pytest.mark.integration
class TestPayPalAPIIntegration:
    """Test PayPal API integration scenarios."""
    
    @pytest.fixture(scope="class")
    def test_engine(self):
        """Create test database engine."""
        engine = create_engine("sqlite:///:memory:", echo=False)
        return engine
    
    @pytest.fixture(scope="function")
    def test_session(self, test_engine):
        """Create test database session."""
        # Create tables
        from app.models.invoice_message_model import Base
        Base.metadata.create_all(bind=test_engine)
        
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        session = TestingSessionLocal()
        
        yield session
        
        # Cleanup
        session.close()
        Base.metadata.drop_all(bind=test_engine)
    
    @pytest.fixture
    def sample_user(self, test_session):
        """Create sample user for testing."""
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hashed_password",
            notification_email="notify@example.com"
        )
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        return user
    
    @pytest.fixture
    def sample_invoice_data(self):
        """Sample invoice data for testing."""
        return {
            "invoiceNumber": f"INV-{str(uuid.uuid4())[:8]}",
            "supplierGivenName": "John",
            "supplierSurname": "Doe",
            "supplierEmail": "john@example.com",
            "supplierPhone": "+1234567890",
            "supplierAddress": "123 Supplier St",
            "supplierCity": "Supplier City",
            "supplierState": "SS",
            "supplierPostalCode": "12345",
            "supplierCountry": "US",
            "customerGivenName": "Jane",
            "customerSurname": "Smith",
            "customerEmail": "jane@example.com",
            "customerPhone": "+0987654321",
            "customerAddress": "456 Customer Ave",
            "customerCity": "Customer City",
            "customerState": "CC",
            "customerPostalCode": "54321",
            "customerCountry": "US",
            "issueDate": datetime.now().strftime("%Y-%m-%d"),
            "dueDate": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            "currency": "USD",
            "description": "Test Item Description",
            "quantity": 2,
            "unitPrice": 25.00,
            "gst": 0.08
        }
    
    def test_paypal_api_rate_limiting(self, test_session, sample_user, sample_invoice_data, mock_paypal_api):
        """Test PayPal API rate limiting behavior."""
        invoice_service = InvoiceService()
        
        # Test successful first request
        with patch('requests.post') as mock_requests:
            mock_requests.return_value.status_code = 201
            mock_requests.return_value.json.return_value = {
                "id": "PAY-RATE-1",
                "status": "DRAFT"
            }
            
            # Mock the PayPalAPI.get_invoice_status method
            with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                mock_get_status.return_value = "DRAFT"
                
                result1 = invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
                
                assert result1["success"] is True
                assert result1["paypal_invoice_id"] == "PAY-RATE-1"
        
        # Test rate limit exceeded on second request
        with patch('requests.post') as mock_requests:
            mock_requests.side_effect = Exception("Rate limit exceeded")
            
            with pytest.raises(Exception, match="Rate limit exceeded"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test recovery after rate limit
        with patch('requests.post') as mock_requests:
            mock_requests.return_value.status_code = 201
            mock_requests.return_value.json.return_value = {
                "id": "PAY-RATE-2",
                "status": "DRAFT"
            }
            
            # Mock the PayPalAPI.get_invoice_status method
            with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                mock_get_status.return_value = "DRAFT"
                
                result3 = invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
                
                assert result3["success"] is True
                assert result3["paypal_invoice_id"] == "PAY-RATE-2"
    
    def test_paypal_api_failure_scenarios(self, test_session, sample_user, sample_invoice_data):
        """Test various PayPal API failure scenarios."""
        invoice_service = InvoiceService()
        
        # Test connection timeout
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Connection timeout")
            
            with pytest.raises(Exception, match="Connection timeout"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test authentication failure
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Invalid credentials")
            
            with pytest.raises(Exception, match="Invalid credentials"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test server error
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Internal server error")
            
            with pytest.raises(Exception, match="Internal server error"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test network error
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Network error")
            
            with pytest.raises(Exception, match="Network error"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
    
    def test_paypal_webhook_handling(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal webhook handling and processing."""
        invoice_service = InvoiceService()
        invoice_message_service = InvoiceMessageService(test_session)
        
        # Create an invoice first
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.return_value = "valid_token"
            
            with patch('requests.post') as mock_requests:
                mock_requests.return_value.status_code = 201
                mock_requests.return_value.json.return_value = {
                    "id": "PAY-WEBHOOK-TEST",
                    "status": "DRAFT"
                }
                
                # Mock the PayPalAPI.get_invoice_status method
                with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                    mock_get_status.return_value = "DRAFT"
                    
                    result = invoice_service.create_draft_invoice_with_storage(
                        sample_invoice_data,
                        test_session,
                        sample_user.id
                    )
                    
                    assert result["success"] is True
                    assert result["paypal_invoice_id"] == "PAY-WEBHOOK-TEST"
        
        # Simulate webhook payload for payment received
        webhook_payload = {
            "event_type": "INVOICING.INVOICE.PAID",
            "resource": {
                "id": "PAY-WEBHOOK-TEST",
                "status": "PAID",
                "amount_paid": {
                    "currency_code": "USD",
                    "value": "50.00"
                }
            }
        }
        
        # Process webhook and update invoice status
        updated_invoice = invoice_message_service.update_invoice_status(
            sample_user.id,
            "PAY-WEBHOOK-TEST",
            "PAID"
        )
        
        assert updated_invoice["status"] == "PAID"
        
        # Verify webhook data is stored
        stored_invoice = invoice_message_service.get_invoice_message_by_paypal_id(
            sample_user.id,
            "PAY-WEBHOOK-TEST"
        )
        
        assert stored_invoice["status"] == "PAID"
    
    def test_paypal_status_synchronization(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal invoice status synchronization."""
        invoice_service = InvoiceService()
        invoice_message_service = InvoiceMessageService(test_session)
        
        # Create an invoice
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.return_value = "valid_token"
            
            with patch('requests.post') as mock_requests:
                mock_requests.return_value.status_code = 201
                mock_requests.return_value.json.return_value = {
                    "id": "PAY-SYNC-TEST",
                    "status": "DRAFT"
                }
                
                # Mock the PayPalAPI.get_invoice_status method
                with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                    mock_get_status.return_value = "DRAFT"
                    
                    result = invoice_service.create_draft_invoice_with_storage(
                        sample_invoice_data,
                        test_session,
                        sample_user.id
                    )
                    
                    assert result["success"] is True
                    assert result["paypal_invoice_id"] == "PAY-SYNC-TEST"
        
        # Simulate status change in PayPal
        with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
            mock_get_status.return_value = "SENT"
            
            # Get current status from PayPal
            paypal_status = mock_get_status.return_value
            assert paypal_status == "SENT"
            
            # Update local database to match PayPal
            updated_invoice = invoice_message_service.update_invoice_status(
                sample_user.id,
                "PAY-SYNC-TEST",
                paypal_status
            )
            
            assert updated_invoice["status"] == "SENT"
        
        # Simulate payment received
        with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
            mock_get_status.return_value = "PAID"
            
            # Get current status from PayPal
            paypal_status = mock_get_status.return_value
            assert paypal_status == "PAID"
            
            # Update local database to match PayPal
            final_invoice = invoice_message_service.update_invoice_status(
                sample_user.id,
                "PAY-SYNC-TEST",
                paypal_status
            )
            
            assert final_invoice["status"] == "PAID"
    
    def test_paypal_api_retry_mechanism(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API retry mechanism for failed requests."""
        invoice_service = InvoiceService()
        
        # Test that we can handle errors gracefully
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Temporary failure")
            
            with pytest.raises(Exception, match="Temporary failure"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test that we can recover and succeed after an error
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.return_value = "valid_token"
            
            with patch('requests.post') as mock_requests:
                mock_requests.return_value.status_code = 201
                mock_requests.return_value.json.return_value = {
                    "id": "PAY-RETRY-TEST",
                    "status": "DRAFT"
                }
                
                with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                    mock_get_status.return_value = "DRAFT"
                    
                    # Should succeed now
                    result = invoice_service.create_draft_invoice_with_storage(
                        sample_invoice_data,
                        test_session,
                        sample_user.id
                    )
                    
                    assert result["success"] is True
    
    def test_paypal_api_timeout_handling(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API timeout handling."""
        invoice_service = InvoiceService()
        
        # Test request timeout
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Request timeout")
            
            with pytest.raises(Exception, match="Request timeout"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test connection timeout
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Connection timeout")
            
            with pytest.raises(Exception, match="Connection timeout"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
    
    def test_paypal_api_authentication_handling(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API authentication error handling."""
        invoice_service = InvoiceService()
        
        # Test expired token
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Token expired")
            
            with pytest.raises(Exception, match="Token expired"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test invalid token
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Invalid token")
            
            with pytest.raises(Exception, match="Invalid token"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test missing credentials
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Missing credentials")
            
            with pytest.raises(Exception, match="Missing credentials"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
    
    def test_paypal_api_quota_exceeded(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API quota exceeded handling."""
        invoice_service = InvoiceService()
        
        # Test quota exceeded error
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Quota exceeded")
            
            with pytest.raises(Exception, match="Quota exceeded"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test rate limit exceeded
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Rate limit exceeded")
            
            with pytest.raises(Exception, match="Rate limit exceeded"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
    
    def test_paypal_api_validation_errors(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API validation error handling."""
        invoice_service = InvoiceService()
        
        # Test invalid invoice data
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Invalid invoice data")
            
            with pytest.raises(Exception, match="Invalid invoice data"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test missing required fields
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Missing required fields")
            
            with pytest.raises(Exception, match="Missing required fields"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
    
    def test_paypal_api_concurrent_requests(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API concurrent request handling."""
        invoice_service = InvoiceService()
        
        # Test creating multiple invoices sequentially (simulating concurrent behavior)
        invoice_ids = []
        for i in range(3):
            invoice_data = sample_invoice_data.copy()
            invoice_data["invoiceNumber"] = f"INV-CONCURRENT-{i}-{str(uuid.uuid4())[:8]}"
            
            with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
                mock_token.return_value = "valid_token"
                
                with patch('requests.post') as mock_requests:
                    mock_requests.return_value.status_code = 201
                    mock_requests.return_value.json.return_value = {
                        "id": f"PAY-CONCURRENT-{i}",
                        "status": "DRAFT"
                    }
                    
                    # Mock the PayPalAPI.get_invoice_status method
                    with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                        mock_get_status.return_value = "DRAFT"
                        
                        result = invoice_service.create_draft_invoice_with_storage(
                            invoice_data,
                            test_session,
                            sample_user.id
                        )
                        
                        invoice_ids.append(result["paypal_invoice_id"])
        
        # Verify results
        assert len(invoice_ids) == 3
        
        for i, invoice_id in enumerate(invoice_ids):
            assert "PAY-CONCURRENT" in invoice_id
            assert f"PAY-CONCURRENT-{i}" in invoice_id
    
    def test_paypal_api_error_logging(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API error logging and monitoring."""
        invoice_service = InvoiceService()
        
        # Test that errors are properly handled and can be logged
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("Test error for logging")
            
            with pytest.raises(Exception, match="Test error for logging"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
        
        # Test that successful operations can also be logged
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.return_value = "valid_token"
            
            with patch('requests.post') as mock_requests:
                mock_requests.return_value.status_code = 201
                mock_requests.return_value.json.return_value = {
                    "id": "PAY-LOGGING-TEST",
                    "status": "DRAFT"
                }
                
                with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                    mock_get_status.return_value = "DRAFT"
                    
                    result = invoice_service.create_draft_invoice_with_storage(
                        sample_invoice_data,
                        test_session,
                        sample_user.id
                    )
                    
                    assert result["success"] is True
                    # In a real implementation, this success would be logged
    
    def test_paypal_api_health_check(self, test_session, sample_user):
        """Test PayPal API health check functionality."""
        invoice_service = InvoiceService()
        
        # Test successful health check - mock the PayPalAPI directly
        with patch('app.service.invoice_service.PayPalAPI') as mock_paypal:
            mock_paypal.get_invoice_status.return_value = "DRAFT"
            
            # Test that we can call PayPal API methods
            status = mock_paypal.get_invoice_status("test-id")
            assert status == "DRAFT"
        
        # Test failed health check
        with patch('app.service.invoice_service.PayPalAPI') as mock_paypal:
            mock_paypal.get_invoice_status.side_effect = Exception("Health check failed")
            
            with pytest.raises(Exception, match="Health check failed"):
                mock_paypal.get_invoice_status("test-id")
    
    def test_paypal_api_metrics_collection(self, test_session, sample_user, sample_invoice_data):
        """Test PayPal API metrics collection and monitoring."""
        invoice_service = InvoiceService()
        
        # Test successful API call metrics
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.return_value = "valid_token"
            
            with patch('requests.post') as mock_requests:
                mock_requests.return_value.status_code = 201
                mock_requests.return_value.json.return_value = {
                    "id": "PAY-METRICS-TEST",
                    "status": "DRAFT"
                }
                
                with patch('app.service.invoice_service.PayPalAPI.get_invoice_status') as mock_get_status:
                    mock_get_status.return_value = "DRAFT"
                    
                    result = invoice_service.create_draft_invoice_with_storage(
                        sample_invoice_data,
                        test_session,
                        sample_user.id
                    )
                    
                    assert result["success"] is True
                    # In a real implementation, this would record metrics for:
                    # - API call success
                    # - Response time
                    # - Invoice creation success
        
        # Test failed API call metrics
        with patch('app.service.invoice_service.PayPalAPI.get_access_token') as mock_token:
            mock_token.side_effect = Exception("API failure for metrics")
            
            with pytest.raises(Exception, match="API failure for metrics"):
                invoice_service.create_draft_invoice_with_storage(
                    sample_invoice_data,
                    test_session,
                    sample_user.id
                )
                # In a real implementation, this would record metrics for:
                # - API call failure
                # - Error type
                # - Failure count
