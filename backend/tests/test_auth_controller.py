import pytest
import json
from unittest.mock import patch, Mock
# Note: app and client fixtures are now provided by conftest.py


class TestAuthController:
    """Test cases for Auth Controller"""
    
    def setup_method(self):
        """Setup test data"""
        self.valid_signup_data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        
        self.valid_login_data = {
            'email': 'test@example.com',
            'password': 'password123'
        }
        
        self.change_password_data = {
            'currentPassword': 'password123',
            'newPassword': 'newpassword123',
            'confirmPassword': 'newpassword123'
        }
    
    @patch('app.controller.auth_controller.auth_service.sign_up')
    def test_signup_success(self, mock_signup, client):
        """Test successful user signup"""
        # Mock service response
        mock_signup.return_value = {
            'message': 'User created successfully',
            'user_id': 1,
            'notification_email': 'test@example.com',
            'note': 'Notification email has been set to your login email by default'
        }
        
        response = client.post(
            '/signup',
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'User created successfully'
        assert data['user_id'] == 1
        assert data['notification_email'] == 'test@example.com'
        
        # Verify service was called correctly
        mock_signup.assert_called_once_with(
            'test@example.com', 'testuser', 'password123', 'password123'
        )
    
    @patch('app.controller.auth_controller.auth_service.sign_up')
    def test_signup_validation_error(self, mock_signup, client):
        """Test signup with validation error"""
        # Mock service raising exception
        from app.exceptions import ValidationError
        mock_signup.side_effect = ValidationError("Email already registered")
        
        response = client.post(
            '/signup',
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Email already registered' in data['error']
    
    @patch('app.controller.auth_controller.auth_service.login')
    def test_login_success(self, mock_login, client):
        """Test successful user login"""
        # Mock service response
        mock_login.return_value = {
            'message': 'Login successful',
            'user_id': 1,
            'email': 'test@example.com',
            'username': 'testuser'
        }
        
        response = client.post(
            '/login',
            data=json.dumps(self.valid_login_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'access_token' in data
        assert data['user_id'] == 1
        assert data['email'] == 'test@example.com'
        assert data['username'] == 'testuser'
        
        # Verify service was called correctly
        mock_login.assert_called_once_with('test@example.com', 'password123')
    
    @patch('app.controller.auth_controller.auth_service.login')
    def test_login_failure(self, mock_login, client):
        """Test login with invalid credentials"""
        # Mock service raising exception
        from app.exceptions import IncorrectPasswordOrEmailError
        mock_login.side_effect = IncorrectPasswordOrEmailError("Incorrect email or password")
        
        response = client.post(
            '/login',
            data=json.dumps(self.valid_login_data),
            content_type='application/json'
        )
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'Incorrect email or password' in data['error']
    
    def test_login_missing_data(self, client):
        """Test login with missing data"""
        response = client.post(
            '/login',
            data=json.dumps({'email': 'test@example.com'}),
            content_type='application/json'
        )
        
        assert response.status_code == 401
    
    @patch('app.data_access.user_repository.UserRepository')
    @patch('app.security.password_utils.verify_password')
    @patch('app.security.password_utils.hash_password')
    def test_change_password_success(self, mock_hash, mock_verify, mock_repo_class, client, auth_headers):
        """Test successful password change"""
        # Mock repository and user
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        mock_user = Mock()
        mock_user.hashed_password = 'old_hash'
        mock_repo.find_by_id.return_value = mock_user
        
        # Mock password verification and hashing
        mock_verify.return_value = True
        mock_hash.return_value = 'new_hash'
        
        response = client.post(
            '/change-password',
            data=json.dumps(self.change_password_data),
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Password updated successfully!'
        
        # Verify repository was called
        mock_repo.find_by_id.assert_called_once_with(1)
        mock_repo.update_user.assert_called_once()
    
    def test_change_password_missing_fields(self, client, auth_headers):
        """Test password change with missing fields"""
        response = client.post(
            '/change-password',
            data=json.dumps({'currentPassword': 'oldpass'}),
            headers=auth_headers
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'All password fields are required' in data['error']
    
    def test_change_password_mismatch(self, client, auth_headers):
        """Test password change with mismatched passwords"""
        data = {
            'currentPassword': 'oldpass',
            'newPassword': 'newpass',
            'confirmPassword': 'different'
        }
        
        response = client.post(
            '/change-password',
            data=json.dumps(data),
            headers=auth_headers
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'New passwords do not match' in data['error']
    
    def test_change_password_too_short(self, client, auth_headers):
        """Test password change with too short password"""
        data = {
            'currentPassword': 'oldpass',
            'newPassword': '123',
            'confirmPassword': '123'
        }
        
        response = client.post(
            '/change-password',
            data=json.dumps(data),
            headers=auth_headers
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'New password must be at least 6 characters' in data['error']
    
    @patch('app.data_access.user_repository.UserRepository')
    def test_get_notification_email_success(self, mock_repo_class, client, auth_headers):
        """Test getting notification email"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.get_notification_email.return_value = 'notify@example.com'
        
        response = client.get('/notification-email', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['notification_email'] == 'notify@example.com'
        
        # Verify repository was called
        mock_repo.get_notification_email.assert_called_once_with(1)
    
    @patch('app.data_access.user_repository.UserRepository')
    def test_update_notification_email_success(self, mock_repo_class, client, auth_headers):
        """Test updating notification email"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.update_notification_email.return_value = Mock()
        
        response = client.put(
            '/notification-email',
            data=json.dumps({'notification_email': 'new@example.com'}),
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['message'] == 'Notification email updated successfully'
        
        # Verify repository was called
        mock_repo.update_notification_email.assert_called_once_with(1, 'new@example.com')
    
    def test_update_notification_email_missing(self, client, auth_headers):
        """Test updating notification email with missing data"""
        response = client.put(
            '/notification-email',
            data=json.dumps({}),
            headers=auth_headers
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Notification email is required' in data['error']
    
    def test_test_notification_success(self, client, auth_headers):
        """Test notification email test endpoint"""
        response = client.post(
            '/test-notification',
            data=json.dumps({'notification_email': 'test@example.com'}),
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'Test notification logged successfully' in data['message']
    
    def test_test_notification_missing_email(self, client, auth_headers):
        """Test notification test with missing email"""
        response = client.post(
            '/test-notification',
            data=json.dumps({}),
            headers=auth_headers
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Notification email is required' in data['error'] 