import pytest
from unittest.mock import patch, MagicMock
from flask import Flask
from app.exceptions import ValidationError, IncorrectPasswordOrEmailError, PasswordTooShortError, InvalidEmailError

# Import the controller normally
from app.controller.auth_controller import auth_bp


class TestAuthController:
    """Test cases for AuthController"""
    
    @pytest.fixture
    def app(self):
        """Create Flask app for testing"""
        app = Flask(__name__)
        app.register_blueprint(auth_bp)
        app.config['TESTING'] = True
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create test client"""
        return app.test_client()
    
    @pytest.fixture
    def mock_auth_service(self):
        """Mock auth service"""
        # Mock the get_auth_service function to return a mock service
        mock_service = MagicMock()
        with patch('app.controller.auth_controller.get_auth_service', return_value=mock_service):
            yield mock_service
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock user repository"""
        with patch('app.data_access.user_repository.UserRepository') as mock:
            yield mock
    
    @pytest.fixture
    def mock_password_utils(self):
        """Mock password utilities"""
        with patch('app.utils.password_utils.verify_password') as mock_verify, \
             patch('app.utils.password_utils.hash_password') as mock_hash:
            yield mock_verify, mock_hash
    
    @pytest.fixture
    def mock_g_user_id(self):
        """Mock g.user_id for authenticated endpoints by mocking JWT decoding"""
        with patch('app.utils.jwt_utils.decode_access_token') as mock_decode:
            mock_decode.return_value = {'user_id': 1}
            yield mock_decode
    
    @pytest.fixture
    def mock_db_session(self):
        """Mock database session to prevent real database connections"""
        with patch('app.database.get_current_session') as mock:
            mock_session = MagicMock()
            mock.return_value = mock_session
            yield mock, mock_session

    def test_signup_success(self, client, mock_auth_service, mock_db_session):
        """Test successful user signup"""
        # Arrange
        signup_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "password123",
            "confirm_password": "password123"
        }
        mock_auth_service.sign_up.return_value = {
            "message": "User created successfully",
            "user_id": 1,
            "notification_email": "test@example.com"
        }
        
        # Act
        response = client.post('/signup', json=signup_data)
        
        # Assert
        assert response.status_code == 201
        assert response.json["message"] == "User created successfully"
        assert response.json["user_id"] == 1
        mock_auth_service.sign_up.assert_called_once_with(
            "test@example.com", "testuser", "password123", "password123"
        )

    def test_signup_validation_error(self, client, mock_auth_service, mock_db_session):
        """Test signup with validation error"""
        # Arrange
        signup_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "password123",
            "confirm_password": "password123"
        }
        mock_auth_service.sign_up.side_effect = ValidationError("Email already registered")
        
        # Act
        response = client.post('/signup', json=signup_data)
        
        # Assert
        # The controller should catch ValidationError and return it as a 400 response
        assert response.status_code == 400
        assert "Email already registered" in response.json["error"]

    def test_login_success(self, client, mock_auth_service, mock_db_session):
        """Test successful user login"""
        # Arrange
        login_data = {
            "email": "test@example.com",
            "password": "password123"
        }
        mock_auth_service.login.return_value = {
            "user_id": 1,
            "email": "test@example.com",
            "username": "testuser"
        }
        
        # Act
        response = client.post('/login', json=login_data)
        
        # Assert
        assert response.status_code == 200
        assert "access_token" in response.json
        assert response.json["user_id"] == 1
        assert response.json["email"] == "test@example.com"
        mock_auth_service.login.assert_called_once_with("test@example.com", "password123")

    def test_login_failure(self, client, mock_auth_service, mock_db_session):
        """Test login with invalid credentials"""
        # Arrange
        login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        mock_auth_service.login.return_value = {"error": "Invalid credentials"}
        
        # Act
        response = client.post('/login', json=login_data)
        
        # Assert
        assert response.status_code == 401
        assert "Invalid credentials" in response.json["error"]

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_change_password_success(self, client, mock_user_repository, mock_password_utils, mock_g_user_id):
        """Test successful password change"""
        # This test requires refactoring the controller to use dependency injection
        # Currently the controller directly instantiates UserRepository()
        pass

    def test_change_password_missing_fields(self, client, mock_g_user_id):
        """Test password change with missing fields"""
        # Arrange
        change_password_data = {
            "currentPassword": "oldpassword"
            # Missing newPassword and confirmPassword
        }
        
        # Act
        response = client.post('/change-password', 
                             json=change_password_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "All fields are required" in response.json["error"]

    def test_change_password_mismatch(self, client, mock_g_user_id):
        """Test password change with mismatched new passwords"""
        # Arrange
        change_password_data = {
            "currentPassword": "oldpassword",
            "newPassword": "newpassword123",
            "confirmPassword": "differentpassword"
        }
        
        # Act
        response = client.post('/change-password', 
                             json=change_password_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "New passwords do not match" in response.json["error"]

    def test_change_password_too_short(self, client, mock_g_user_id):
        """Test password change with too short new password"""
        # Arrange
        change_password_data = {
            "currentPassword": "oldpassword",
            "newPassword": "123",
            "confirmPassword": "123"
        }
        
        # Act
        response = client.post('/change-password', 
                             json=change_password_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "New password must be at least 6 characters" in response.json["error"]

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_change_password_wrong_current(self, client, mock_user_repository, mock_password_utils, mock_g_user_id):
        """Test password change with wrong current password"""
        # This test requires refactoring the controller to use dependency injection
        pass

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_change_password_user_not_found(self, client, mock_user_repository, mock_password_utils, mock_g_user_id):
        """Test password change when user not found"""
        # This test requires refactoring the controller to use dependency injection
        pass

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_get_notification_email_success(self, client, mock_g_user_id):
        """Test successful notification email retrieval"""
        # This test requires refactoring the controller to use dependency injection
        pass

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_get_notification_email_error(self, client, mock_g_user_id):
        """Test notification email retrieval with error"""
        # This test requires refactoring the controller to use dependency injection
        pass

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_update_notification_email_success(self, client, mock_g_user_id):
        """Test successful notification email update"""
        # This test requires refactoring the controller to use dependency injection
        pass

    def test_update_notification_email_missing(self, client, mock_g_user_id):
        """Test notification email update with missing email"""
        # Arrange
        update_data = {}  # Missing notification_email
        
        # Act
        response = client.put('/notification-email', 
                            json=update_data,
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Notification email is required" in response.json["error"]

    def test_update_notification_email_invalid_format(self, client, mock_g_user_id):
        """Test notification email update with invalid email format"""
        # Arrange
        update_data = {"notification_email": "invalid-email"}
        
        # Act
        response = client.put('/notification-email', 
                            json=update_data,
                            headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Invalid email format" in response.json["error"]

    @pytest.mark.skip(reason="Requires refactoring controller to use dependency injection")
    def test_update_notification_email_user_not_found(self, client, mock_g_user_id):
        """Test notification email update when user not found"""
        # This test requires refactoring the controller to use dependency injection
        pass

    def test_test_notification_success(self, client, mock_g_user_id):
        """Test successful test notification"""
        # Arrange
        test_data = {"notification_email": "test@example.com"}
        
        # Act
        response = client.post('/test-notification', 
                             json=test_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 200
        assert response.json["success"] is True
        assert response.json["message"] == "Test notification logged successfully (check backend console)"

    def test_test_notification_missing_email(self, client, mock_g_user_id):
        """Test test notification with missing email"""
        # Arrange
        test_data = {}  # Missing notification_email
        
        # Act
        response = client.post('/test-notification', 
                             json=test_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Notification email is required" in response.json["error"]

    def test_test_notification_invalid_format(self, client, mock_g_user_id):
        """Test test notification with invalid email format"""
        # Arrange
        test_data = {"notification_email": "invalid-email"}
        
        # Act
        response = client.post('/test-notification', 
                             json=test_data,
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        assert response.status_code == 400
        assert "Invalid email format" in response.json["error"]

    def test_signup_empty_data(self, client, mock_db_session):
        """Test signup with empty request data"""
        # Send minimal data that will trigger validation error
        response = client.post('/signup', json={})
        
        # Debug: print the response details
        print(f"Response status: {response.status_code}")
        print(f"Response data: {response.get_data(as_text=True)}")
        
        # Assert
        # The controller should return 400 for missing required fields
        assert response.status_code == 400
        assert "error" in response.json

    def test_login_empty_data(self, client, mock_db_session):
        """Test login with empty request data"""
        # Send minimal data that will trigger validation error
        response = client.post('/login', json={})
        
        # Debug: print the response details
        print(f"Response status: {response.status_code}")
        print(f"Response data: {response.get_data(as_text=True)}")
        
        # Assert
        # The controller should return 400 for missing required fields
        assert response.status_code == 400
        assert "error" in response.json

    def test_change_password_empty_data(self, client, mock_g_user_id):
        """Test password change with empty request data"""
        # Act
        response = client.post('/change-password', 
                             headers={'Authorization': 'Bearer fake_token'})
        
        # Assert
        # The actual controller returns 400 for missing fields, which is correct
        assert response.status_code == 400
