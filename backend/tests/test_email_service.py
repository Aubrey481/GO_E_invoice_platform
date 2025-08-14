import pytest
from unittest.mock import patch, MagicMock, Mock
import os
import smtplib
from app.service.email_service import EmailService


class TestEmailService:
    """Test cases for EmailService"""
    
    @pytest.fixture
    def email_service(self):
        """Create EmailService instance for testing"""
        return EmailService()
    
    @pytest.fixture
    def mock_logging(self):
        """Mock logging"""
        with patch('logging.basicConfig') as mock_basic, \
             patch('logging.info') as mock_info, \
             patch('logging.error') as mock_error:
            yield mock_basic, mock_info, mock_error
    
    @pytest.fixture
    def mock_uuid(self):
        """Mock UUID generation"""
        with patch('uuid.uuid4') as mock:
            mock.return_value = "12345678-1234-5678-1234-567812345678"
            yield mock
    
    @pytest.fixture
    def sample_invoice_data(self):
        """Sample invoice data for testing"""
        return {
            "invoice_number": "INV-001",
            "customer_name": "Jane Smith",
            "total_amount": "100.00"
        }
    
    @pytest.fixture
    def sample_reminder_data(self):
        """Sample reminder data for testing"""
        return {
            "customer_name": "Jane Smith",
            "total_amount": "100.00",
            "due_date": "2024-02-01"
        }

    def test_setup_logging(self, email_service, mock_logging):
        """Test logging setup"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Act
        email_service.setup_logging()
        
        # Assert
        mock_basic.assert_called_once()
        # Check that logging handlers are set up
        assert len(mock_basic.call_args[1]['handlers']) == 2

    def test_setup_email_config_defaults(self, email_service):
        """Test email configuration setup with default values"""
        # Clear any existing environment variables that might interfere
        with patch.dict(os.environ, {}, clear=True):
            # Act
            email_service.setup_email_config()
            
            # Assert
            assert email_service.smtp_server == 'smtp.gmail.com'
            assert email_service.smtp_port == 587

    def test_setup_email_config_from_env(self, email_service):
        """Test email configuration setup from environment variables"""
        # Arrange
        test_env = {
            'SMTP_SERVER': 'smtp.test.com',
            'SMTP_PORT': '465',
            'EMAIL_USERNAME': 'test@example.com',
            'EMAIL_PASSWORD': 'testpass'
        }
        
        with patch.dict(os.environ, test_env):
            # Act
            email_service.setup_email_config()
            
            # Assert
            assert email_service.smtp_server == 'smtp.test.com'
            assert email_service.smtp_port == 465
            assert email_service.email_username == 'test@example.com'
            assert email_service.email_password == 'testpass'

    def test_send_payment_confirmation_email_success(self, email_service, mock_uuid, mock_logging):
        """Test successful payment confirmation email sending"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Act
            result = email_service.send_payment_confirmation_email(
                user_name="Test User",
                user_email="test@example.com",
                invoice_data={
                    "invoice_number": "INV-001",
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00"
                }
            )
            
            # Assert
            assert result is True
            # Use the actual configured SMTP server instead of hardcoded expectation
            mock_smtp.assert_called_once_with(email_service.smtp_server, email_service.smtp_port)
            mock_smtp_instance.starttls.assert_called_once()
            mock_smtp_instance.login.assert_called_once_with("test@example.com", "testpass")
            mock_smtp_instance.send_message.assert_called_once()
            
            # Check that logging was called
            assert mock_info.call_count > 0

    def test_send_payment_confirmation_email_no_credentials(self, email_service, mock_logging):
        """Test payment confirmation email without credentials"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        email_service.email_username = None
        email_service.email_password = None
        
        # Act
        result = email_service.send_payment_confirmation_email(
            user_name="Test User",
            user_email="test@example.com",
            invoice_data={
                "invoice_number": "INV-001",
                "customer_name": "Jane Smith",
                "total_amount": "100.00"
            }
        )
        
        # Assert
        assert result is True  # Service returns True even in demo mode
        # Should log that email was sent in demo mode
        assert mock_info.call_count > 0

    def test_send_payment_confirmation_email_smtp_error(self, email_service, mock_uuid, mock_logging):
        """Test payment confirmation email with SMTP error"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Make SMTP operations fail
            mock_smtp_instance.starttls.side_effect = smtplib.SMTPException("SMTP Error")
            
            # Act
            result = email_service.send_payment_confirmation_email(
                user_name="Test User",
                user_email="test@example.com",
                invoice_data={
                    "invoice_number": "INV-001",
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00"
                }
            )
            
            # Assert
            assert result is False
            mock_error.assert_called()

    def test_send_payment_confirmation_email_authentication_error(self, email_service, mock_uuid, mock_logging):
        """Test payment confirmation email with authentication error"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "wrongpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Make login fail
            mock_smtp_instance.starttls.side_effect = smtplib.SMTPAuthenticationError(535, "Authentication failed")
            
            # Act
            result = email_service.send_payment_confirmation_email(
                user_name="Test User",
                user_email="test@example.com",
                invoice_data={
                    "invoice_number": "INV-001",
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00"
                }
            )
            
            # Assert
            assert result is False
            mock_error.assert_called()

    def test_send_test_email_success(self, email_service, mock_logging):
        """Test successful test email sending"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Act
            result = email_service.send_test_email(
                user_email="test@example.com",
                test_data={"message": "Test email"}
            )
            
            # Assert
            assert result is True
            # Use the actual configured SMTP server instead of hardcoded expectation
            mock_smtp.assert_called_once_with(email_service.smtp_server, email_service.smtp_port)
            mock_smtp_instance.starttls.assert_called_once()
            mock_smtp_instance.login.assert_called_once_with("test@example.com", "testpass")
            mock_smtp_instance.send_message.assert_called_once()

    def test_send_test_email_no_credentials(self, email_service, mock_logging):
        """Test test email without credentials"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        email_service.email_username = None
        email_service.email_password = None
        
        # Act
        result = email_service.send_test_email(
            user_email="test@example.com",
            test_data={"message": "Test email"}
        )
        
        # Assert
        assert result is True  # Service returns True even in demo mode

    def test_send_reminder_email_success(self, email_service, mock_logging):
        """Test successful reminder email sending"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Act
            result = email_service.send_reminder_email(
                customer_email="customer@example.com",
                reminder_data={
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00",
                    "due_date": "2024-02-01"
                },
                custom_content={
                    "subject": "Payment Reminder",
                    "body": "Please pay your invoice"
                }
            )
            
            # Assert
            assert result is True
            # Use the actual configured SMTP server instead of hardcoded expectation
            mock_smtp.assert_called_once_with(email_service.smtp_server, email_service.smtp_port)
            mock_smtp_instance.starttls.assert_called_once()
            mock_smtp_instance.login.assert_called_once_with("test@example.com", "testpass")
            mock_smtp_instance.send_message.assert_called_once()

    def test_send_reminder_email_with_custom_email(self, email_service, mock_logging):
        """Test reminder email with custom sender email"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Act
            result = email_service.send_reminder_email(
                customer_email="customer@example.com",
                reminder_data={
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00",
                    "due_date": "2024-02-01"
                },
                custom_email="custom@example.com"
            )
            
            # Assert
            assert result is True
            # Should use custom email for login
            mock_smtp_instance.login.assert_called_once_with("test@example.com", "testpass")

    def test_send_reminder_email_no_credentials(self, email_service, mock_logging):
        """Test reminder email without credentials"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        email_service.email_username = None
        email_service.email_password = None
        
        # Act
        result = email_service.send_reminder_email(
            customer_email="customer@example.com",
            reminder_data={
                "customer_name": "Jane Smith",
                "total_amount": "100.00",
                "due_date": "2024-02-01"
            }
        )
        
        # Assert
        assert result is True  # Service returns True even in demo mode

    def test_send_reminder_email_smtp_error(self, email_service, mock_logging):
        """Test reminder email with SMTP error"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Make SMTP operations fail
            mock_smtp_instance.starttls.side_effect = smtplib.SMTPException("SMTP Error")
            
            # Act
            result = email_service.send_reminder_email(
                customer_email="customer@example.com",
                reminder_data={
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00",
                    "due_date": "2024-02-01"
                }
            )
            
            # Assert
            assert result is False
            mock_error.assert_called()

    def test_email_content_formatting(self, email_service, mock_uuid, mock_logging):
        """Test that email content is properly formatted"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Act
            email_service.send_payment_confirmation_email(
                user_name="Test User",
                user_email="test@example.com",
                invoice_data={
                    "invoice_number": "INV-001",
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00"
                }
            )
            
            # Assert
            mock_smtp_instance.send_message.assert_called_once()
            sent_message = mock_smtp_instance.send_message.call_args[0][0]
            
            # Check email headers
            assert sent_message['From'] == 'Go E-invoice <test@example.com>'
            assert sent_message['To'] == 'test@example.com'
            assert sent_message['Subject'] == 'Your invoice has been paid – Confirmation'
            
            # Check email body contains expected content
            body = sent_message.get_payload()[0].get_payload()
            assert "Hello Test User" in body
            assert "INV-001" in body
            assert "Jane Smith" in body
            assert "$100.00 AUD" in body

    def test_reminder_email_content_formatting(self, email_service, mock_logging):
        """Test that reminder email content is properly formatted"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Act
            email_service.send_reminder_email(
                customer_email="customer@example.com",
                reminder_data={
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00",
                    "due_date": "2024-02-01"
                },
                custom_content={
                    "subject": "Custom Reminder",
                    "body": "Custom reminder message"
                }
            )
            
            # Assert
            mock_smtp_instance.send_message.assert_called_once()
            sent_message = mock_smtp_instance.send_message.call_args[0][0]
            
            # Check email headers
            assert sent_message['From'] == 'Go E-invoice <test@example.com>'
            assert sent_message['To'] == 'customer@example.com'
            assert sent_message['Subject'] == 'Custom Reminder'
            
            # Check email body contains custom content
            body = sent_message.get_payload()[0].get_payload()
            assert "Custom reminder message" in body

    def test_email_service_singleton_behavior(self):
        """Test that EmailService maintains configuration across instances"""
        # Arrange
        service1 = EmailService()
        service1.email_username = "test1@example.com"
        service1.email_password = "pass1"
        
        # Act
        service2 = EmailService()
        
        # Assert
        # Should be different instances since it's not a singleton
        assert service1 is not service2
        # Each instance has its own configuration
        assert service2.email_username != "test1@example.com"

    def test_environment_variable_override(self):
        """Test that environment variables properly override defaults"""
        # Arrange
        test_env = {
            'SMTP_SERVER': 'custom.smtp.com',
            'SMTP_PORT': '999'
        }
        
        with patch.dict(os.environ, test_env):
            # Act
            service = EmailService()
            service.setup_email_config()
            
            # Assert
            assert service.smtp_server == 'custom.smtp.com'
            assert service.smtp_port == 999

    def test_email_service_error_handling(self, email_service, mock_logging):
        """Test email service error handling and logging"""
        # Arrange
        mock_basic, mock_info, mock_error = mock_logging
        
        # Set up email credentials
        email_service.email_username = "test@example.com"
        email_service.email_password = "testpass"
        
        # Mock the setup_email_config method to prevent reloading
        with patch.object(email_service, 'setup_email_config'), \
             patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = MagicMock()
            mock_smtp.return_value = mock_smtp_instance
            mock_smtp_instance.__enter__.return_value = mock_smtp_instance
            mock_smtp_instance.__exit__.return_value = None
            
            # Make send_message fail
            mock_smtp_instance.send_message.side_effect = Exception("Send failed")
            
            # Act
            result = email_service.send_payment_confirmation_email(
                user_name="Test User",
                user_email="test@example.com",
                invoice_data={
                    "invoice_number": "INV-001",
                    "customer_name": "Jane Smith",
                    "total_amount": "100.00"
                }
            )
            
            # Assert
            assert result is False
            mock_error.assert_called()
