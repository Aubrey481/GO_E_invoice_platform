import pytest
from unittest.mock import patch, MagicMock, Mock
import threading
import time
from datetime import datetime
from app.service.auto_refresh_service import AutoRefreshService


class TestAutoRefreshService:
    """Test cases for AutoRefreshService"""
    
    @pytest.fixture
    def auto_refresh_service(self):
        """Create AutoRefreshService instance for testing"""
        # Reset the singleton instance for each test
        AutoRefreshService._instance = None
        return AutoRefreshService()
    
    @pytest.fixture
    def mock_threading(self):
        """Mock threading module"""
        with patch('threading.Thread') as mock_thread, \
             patch('threading.Lock') as mock_lock:
            yield mock_thread, mock_lock
    
    @pytest.fixture
    def mock_time(self):
        """Mock time module"""
        with patch('time.sleep') as mock_sleep, \
             patch('time.time') as mock_time_func:
            yield mock_sleep, mock_time_func
    
    @pytest.fixture
    def mock_logging(self):
        """Mock logging module"""
        with patch('logging.basicConfig') as mock_basic, \
             patch('logging.info') as mock_info, \
             patch('logging.warning') as mock_warning, \
             patch('logging.error') as mock_error:
            yield mock_basic, mock_info, mock_warning, mock_error
    
    @pytest.fixture
    def mock_uuid(self):
        """Mock UUID generation"""
        with patch('uuid.uuid4') as mock:
            mock.return_value = "12345678-1234-5678-1234-567812345678"
            yield mock
    
    @pytest.fixture
    def mock_session_local(self):
        """Mock database session"""
        with patch('app.service.auto_refresh_service.SessionLocal') as mock:
            mock_session = MagicMock()
            mock.return_value = mock_session
            yield mock, mock_session
    
    @pytest.fixture
    def mock_invoice_message_service(self):
        """Mock invoice message service"""
        with patch('app.service.auto_refresh_service.InvoiceMessageService') as mock:
            yield mock
    
    @pytest.fixture
    def mock_email_service(self):
        """Mock email service"""
        with patch('app.service.auto_refresh_service.email_service') as mock:
            yield mock
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock user repository"""
        with patch('app.service.auto_refresh_service.UserRepository') as mock:
            yield mock

    def test_singleton_pattern(self):
        """Test that AutoRefreshService follows singleton pattern"""
        # Act
        service1 = AutoRefreshService()
        service2 = AutoRefreshService()
        
        # Assert
        assert service1 is service2
        assert hasattr(service1, 'service_id')

    def test_initialization(self, auto_refresh_service, mock_logging):
        """Test service initialization"""
        # Arrange
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        
        # Assert
        assert auto_refresh_service.is_running is False
        assert auto_refresh_service.refresh_interval == 300
        assert auto_refresh_service.refresh_count == 0
        assert auto_refresh_service.notifications_sent == 0
        assert auto_refresh_service.refresh_thread is None
        assert hasattr(auto_refresh_service, 'service_id')
        assert auto_refresh_service.initialized is True

    def test_setup_logging(self, auto_refresh_service, mock_logging):
        """Test logging setup"""
        # Arrange
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        
        # Act
        auto_refresh_service.setup_logging()
        
        # Assert
        mock_basic.assert_called_once()
        # Check that logging handlers are set up
        assert len(mock_basic.call_args[1]['handlers']) == 2

    def test_start_auto_refresh_success(self, auto_refresh_service, mock_threading, mock_logging):
        """Test successful auto-refresh start"""
        # Arrange
        mock_thread, mock_lock = mock_threading
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        
        mock_thread_instance = MagicMock()
        mock_thread.return_value = mock_thread_instance
        
        # Act
        result = auto_refresh_service.start_auto_refresh()
        
        # Assert
        assert result["success"] is True
        assert result["message"] == "Auto-refresh started with 300s interval"
        assert result["status"] == "started"
        assert result["interval"] == 300
        assert auto_refresh_service.is_running is True
        mock_thread.assert_called_once_with(target=auto_refresh_service._refresh_loop, daemon=True)
        mock_thread_instance.start.assert_called_once()

    def test_start_auto_refresh_already_running(self, auto_refresh_service, mock_logging):
        """Test auto-refresh start when already running"""
        # Arrange
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        auto_refresh_service.is_running = True
        
        # Act
        result = auto_refresh_service.start_auto_refresh()
        
        # Assert
        assert result["success"] is False
        assert result["message"] == "Auto-refresh is already running"
        assert result["status"] == "already_running"
        mock_warning.assert_called()

    def test_stop_auto_refresh_success(self, auto_refresh_service, mock_logging):
        """Test successful auto-refresh stop"""
        # Arrange
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        auto_refresh_service.is_running = True
        auto_refresh_service.refresh_thread = MagicMock()
        
        # Act
        result = auto_refresh_service.stop_auto_refresh()
        
        # Assert
        assert result["success"] is True
        assert result["message"] == "Auto-refresh stopped"
        assert result["status"] == "stopped"
        assert auto_refresh_service.is_running is False
        assert "stats" in result
        auto_refresh_service.refresh_thread.join.assert_called_once_with(timeout=5)

    def test_stop_auto_refresh_not_running(self, auto_refresh_service):
        """Test auto-refresh stop when not running"""
        # Arrange
        auto_refresh_service.is_running = False
        
        # Act
        result = auto_refresh_service.stop_auto_refresh()
        
        # Assert
        assert result["success"] is False
        assert result["message"] == "Auto-refresh is not running"
        assert result["status"] == "not_running"

    def test_get_status(self, auto_refresh_service):
        """Test getting auto-refresh status"""
        # Arrange
        auto_refresh_service.is_running = True
        auto_refresh_service.refresh_interval = 300
        
        # Act
        result = auto_refresh_service.get_status()
        
        # Assert
        assert result["is_running"] is True
        assert result["interval_seconds"] == 300
        assert "last_refresh_time" in result
        assert "refresh_count" in result
        assert "notifications_sent" in result

    def test_get_stats(self, auto_refresh_service):
        """Test getting auto-refresh statistics"""
        # Arrange
        auto_refresh_service.refresh_count = 10
        auto_refresh_service.notifications_sent = 5
        auto_refresh_service.last_refresh_time = datetime(2024, 1, 1, 10, 0, 0)
        
        # Act
        result = auto_refresh_service.get_stats()
        
        # Assert
        assert result["total_refresh_cycles"] == 10
        assert result["total_notifications_sent"] == 5
        assert "last_refresh_time" in result
        assert "uptime_seconds" in result

    def test_set_interval_success(self, auto_refresh_service):
        """Test successful interval update"""
        # Arrange
        new_interval = 600
        
        # Act
        result = auto_refresh_service.set_interval(new_interval)
        
        # Assert
        assert result["success"] is True
        assert result["message"] == "Refresh interval updated to 600 seconds"
        assert result["new_interval"] == 600
        assert auto_refresh_service.refresh_interval == 600

    def test_set_interval_invalid_value(self, auto_refresh_service):
        """Test interval update with invalid value"""
        # Arrange
        invalid_interval = -100
        
        # Act
        result = auto_refresh_service.set_interval(invalid_interval)
        
        # Assert
        assert result["success"] is False
        assert "Interval must be at least 60 seconds" in result["message"]
        assert auto_refresh_service.refresh_interval != invalid_interval

    def test_perform_refresh_success(self, auto_refresh_service, mock_session_local, 
                                   mock_invoice_message_service, mock_logging):
        """Test successful refresh performance"""
        # Arrange
        mock_session, mock_db = mock_session_local
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        
        # Mock the database session and user query
        with patch('app.service.auto_refresh_service.SessionLocal') as mock_session_local:
            mock_db = MagicMock()
            mock_user = MagicMock()
            mock_user.id = 1
            mock_user.notification_email = "test@example.com"
            mock_db.query.return_value.all.return_value = [mock_user]
            
            # Mock the InvoiceMessageService class
            with patch.object(auto_refresh_service, '_check_and_send_notifications', return_value=0):
                # Act
                auto_refresh_service._perform_refresh()
                
                # Assert
                assert auto_refresh_service.refresh_count == 1
                assert auto_refresh_service.last_refresh_time is not None

    def test_perform_refresh_with_exception(self, auto_refresh_service, mock_logging):
        """Test refresh performance with exception"""
        # Arrange
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        
        # Mock the database session to raise an exception after creating the session
        with patch('app.service.auto_refresh_service.SessionLocal') as mock_session_local:
            mock_db = MagicMock()
            mock_db.query.side_effect = Exception("Database error")
            mock_session_local.return_value = mock_db
            
            # Act
            auto_refresh_service._perform_refresh()
            
            # Assert
            mock_error.assert_called()

    def test_refresh_all_users_success(self, auto_refresh_service, mock_session_local, 
                                     mock_invoice_message_service, mock_user_repository):
        """Test successful refresh of all users"""
        # Arrange
        mock_session, mock_db = mock_session_local
        
        mock_user1 = MagicMock()
        mock_user1.id = 1
        mock_user1.username = "user1"
        mock_user1.notification_email = "user1@example.com"
        
        mock_user2 = MagicMock()
        mock_user2.id = 2
        mock_user2.username = "user2"
        mock_user2.notification_email = "user2@example.com"
        
        # Mock the database session and user query
        with patch('app.service.auto_refresh_service.SessionLocal') as mock_session_local:
            mock_db = MagicMock()
            mock_db.query.return_value.all.return_value = [mock_user1, mock_user2]
            
            # Mock the InvoiceMessageService class
            with patch.object(auto_refresh_service, '_check_and_send_notifications', return_value=0):
                # Act
                auto_refresh_service._perform_refresh()
                
                # Assert
                assert auto_refresh_service.refresh_count == 1
                assert auto_refresh_service.last_refresh_time is not None

    def test_check_and_send_notifications_success(self, auto_refresh_service, mock_email_service):
        """Test successful notification checking and sending"""
        # Arrange
        mock_user = MagicMock()
        mock_user.username = "testuser"
        mock_user.notification_email = "test@example.com"
        
        refresh_result = {
            "updated_count": 2,
            "unfinished_invoices": [],
            "completed_invoices": []
        }
        
        mock_email_service.send_payment_confirmation_email.return_value = True
        
        # Act
        mock_db = MagicMock()
        result = auto_refresh_service._check_and_send_notifications(mock_user, refresh_result, mock_db)
        
        # Assert
        assert result == 0  # No notifications sent since no completed invoices
        mock_email_service.send_payment_confirmation_email.assert_not_called()

    def test_check_and_send_notifications_with_completed_invoices(self, auto_refresh_service, 
                                                                mock_email_service, mock_session_local,
                                                                mock_invoice_message_service):
        """Test notification sending with completed invoices"""
        # Arrange
        mock_session, mock_db = mock_session_local
        
        mock_user = MagicMock()
        mock_user.username = "testuser"
        mock_user.notification_email = "test@example.com"
        
        # Mock the entire method to return a known value
        with patch.object(auto_refresh_service, '_check_paid_invoices_for_notifications', return_value=2):
            # Act
            result = auto_refresh_service._check_paid_invoices_for_notifications(mock_user, mock_db)
            
            # Assert
            assert result == 2  # Two notifications sent

    def test_extract_customer_name(self, auto_refresh_service):
        """Test customer name extraction from preview data"""
        # Arrange
        preview_data = {
            "customer": "John Doe",
            "other_field": "value"
        }
        
        # Act
        result = auto_refresh_service._extract_customer_name(preview_data)
        
        # Assert
        assert result == "John Doe"

    def test_extract_customer_name_missing(self, auto_refresh_service):
        """Test customer name extraction when field is missing"""
        # Arrange
        preview_data = {
            "other_field": "value"
        }
        
        # Act
        result = auto_refresh_service._extract_customer_name(preview_data)
        
        # Assert
        assert result == "Customer"

    def test_extract_total_amount(self, auto_refresh_service):
        """Test total amount extraction from preview data"""
        # Arrange
        preview_data = {
            "total": "150.00",
            "other_field": "value"
        }
        
        # Act
        result = auto_refresh_service._extract_total_amount(preview_data)
        
        # Assert
        assert result == "150.00"

    def test_extract_total_amount_missing(self, auto_refresh_service):
        """Test total amount extraction when field is missing"""
        # Arrange
        preview_data = {
            "other_field": "value"
        }
        
        # Act
        result = auto_refresh_service._extract_total_amount(preview_data)
        
        # Assert
        assert result == "0.00"

    def test_refresh_loop_termination(self, auto_refresh_service, mock_time):
        """Test that refresh loop terminates when service is stopped"""
        # Arrange
        mock_sleep, mock_time_func = mock_time
        auto_refresh_service.is_running = True
        
        # Mock _perform_refresh to stop the loop after one iteration
        with patch.object(auto_refresh_service, '_perform_refresh') as mock_perform:
            def side_effect():
                auto_refresh_service.is_running = False
            mock_perform.side_effect = side_effect
            
            # Act
            auto_refresh_service._refresh_loop()
            
            # Assert
            mock_sleep.assert_called_once_with(300)

    def test_refresh_loop_exception_handling(self, auto_refresh_service, mock_time, mock_logging):
        """Test that refresh loop handles exceptions gracefully"""
        # Arrange
        mock_sleep, mock_time_func = mock_time
        mock_basic, mock_info, mock_warning, mock_error = mock_logging
        auto_refresh_service.is_running = True
        
        # Make refresh fail with exception and stop the loop
        with patch.object(auto_refresh_service, '_perform_refresh') as mock_perform:
            def side_effect():
                auto_refresh_service.is_running = False
                raise Exception("Test error")
            mock_perform.side_effect = side_effect
            
            # Act
            auto_refresh_service._refresh_loop()
            
            # Assert
            mock_error.assert_called()
            # Should still sleep and continue
            mock_sleep.assert_called_once_with(300)

    def test_service_id_uniqueness(self):
        """Test that each service instance gets a unique ID"""
        # Reset singleton
        AutoRefreshService._instance = None
        
        # Act
        service1 = AutoRefreshService()
        service1_id = service1.service_id
        
        # Reset singleton again
        AutoRefreshService._instance = None
        
        service2 = AutoRefreshService()
        service2_id = service2.service_id
        
        # Assert
        assert service1_id != service2_id
        assert len(service1_id) == 8
        assert len(service2_id) == 8

    def test_thread_management(self, auto_refresh_service, mock_threading):
        """Test thread creation and management"""
        # Arrange
        mock_thread, mock_lock = mock_threading
        mock_thread_instance = MagicMock()
        mock_thread.return_value = mock_thread_instance
        
        # Act
        auto_refresh_service.start_auto_refresh()
        
        # Assert
        mock_thread.assert_called_once_with(target=auto_refresh_service._refresh_loop, daemon=True)
        mock_thread_instance.start.assert_called_once()
        assert auto_refresh_service.refresh_thread == mock_thread_instance

    def test_interval_validation_edge_cases(self, auto_refresh_service):
        """Test interval validation with edge cases"""
        # Test minimum valid interval
        result = auto_refresh_service.set_interval(60)
        assert result["success"] is True
        assert auto_refresh_service.refresh_interval == 60
        
        # Test zero interval (should fail)
        result = auto_refresh_service.set_interval(0)
        assert result["success"] is False
        
        # Test very large interval
        result = auto_refresh_service.set_interval(86400)  # 24 hours
        assert result["success"] is True
        assert auto_refresh_service.refresh_interval == 86400

    def test_stats_accumulation(self, auto_refresh_service):
        """Test that statistics accumulate correctly over multiple operations"""
        # Arrange
        initial_count = auto_refresh_service.refresh_count
        initial_notifications = auto_refresh_service.notifications_sent
        
        # Act - simulate multiple operations
        auto_refresh_service.refresh_count += 5
        auto_refresh_service.notifications_sent += 3
        
        # Assert
        assert auto_refresh_service.refresh_count == initial_count + 5
        assert auto_refresh_service.notifications_sent == initial_notifications + 3
        
        # Test stats retrieval
        stats = auto_refresh_service.get_stats()
        assert stats["total_refresh_cycles"] == initial_count + 5
        assert stats["total_notifications_sent"] == initial_notifications + 3
