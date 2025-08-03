import pytest
from unittest.mock import Mock, patch
from app.service.auth_service import AuthService
from app.exceptions import ValidationError, IncorrectPasswordOrEmailError, PasswordTooShortError, InvalidEmailError


class TestAuthService:
    """Test cases for AuthService"""
    
    def setup_method(self):
        """Setup test data"""
        self.auth_service = AuthService()
        self.valid_email = 'test@example.com'
        self.valid_username = 'testuser'
        self.valid_password = 'password123'
    
    @patch('app.service.auth_service.UserRepository')
    def test_sign_up_success(self, mock_repo_class):
        """Test successful user signup"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_email.return_value = None  # User doesn't exist
        
        # Mock user creation
        mock_user = Mock()
        mock_user.id = 1
        mock_user.notification_email = 'test@example.com'
        mock_repo.save_user.return_value = mock_user
        
        # Test
        result = self.auth_service.sign_up(
            self.valid_email,
            self.valid_username,
            self.valid_password,
            self.valid_password
        )
        
        # Assertions
        assert result['message'] == 'User created successfully'
        assert result['user_id'] == 1
        assert result['notification_email'] == 'test@example.com'
        assert 'note' in result
        
        # Verify repository was called
        mock_repo.find_by_email.assert_called_once_with(self.valid_email)
        mock_repo.save_user.assert_called_once()
    
    @patch('app.service.auth_service.UserRepository')
    def test_sign_up_email_already_exists(self, mock_repo_class):
        """Test signup with existing email"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_email.return_value = Mock()  # User exists
        
        # Test
        with pytest.raises(ValidationError, match="Email already registered"):
            self.auth_service.sign_up(
                self.valid_email,
                self.valid_username,
                self.valid_password,
                self.valid_password
            )
    
    def test_sign_up_invalid_email(self):
        """Test signup with invalid email"""
        invalid_emails = [
            'invalid-email',
            'test@',
            '@example.com',
            'test..test@example.com',
            ''
        ]
        
        for email in invalid_emails:
            with pytest.raises(InvalidEmailError):
                self.auth_service.sign_up(
                    email,
                    self.valid_username,
                    self.valid_password,
                    self.valid_password
                )
    
    def test_sign_up_invalid_username(self):
        """Test signup with invalid username"""
        # Test empty username
        with pytest.raises(ValidationError, match="Username is required"):
            self.auth_service.sign_up(
                self.valid_email,
                '',
                self.valid_password,
                self.valid_password
            )
        
        # Test username too long
        long_username = 'a' * 16
        with pytest.raises(ValidationError, match="Username is required"):
            self.auth_service.sign_up(
                self.valid_email,
                long_username,
                self.valid_password,
                self.valid_password
            )
    
    def test_sign_up_password_too_short(self):
        """Test signup with password too short"""
        short_password = '123'
        
        with pytest.raises(PasswordTooShortError):
            self.auth_service.sign_up(
                self.valid_email,
                self.valid_username,
                short_password,
                short_password
            )
    
    def test_sign_up_password_mismatch(self):
        """Test signup with password mismatch"""
        with pytest.raises(ValidationError, match="Passwords do not match"):
            self.auth_service.sign_up(
                self.valid_email,
                self.valid_username,
                self.valid_password,
                'different_password'
            )
    
    @patch('app.service.auth_service.UserRepository')
    def test_login_success(self, mock_repo_class):
        """Test successful login"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Mock user
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = self.valid_email
        mock_user.username = self.valid_username
        mock_user.hashed_password = 'hashed_password'
        mock_repo.find_by_email.return_value = mock_user
        
        # Mock password verification
        with patch('app.service.auth_service.verify_password') as mock_verify:
            mock_verify.return_value = True
            
            # Test
            result = self.auth_service.login(self.valid_email, self.valid_password)
            
            # Assertions
            assert result['message'] == 'Login successful'
            assert result['user_id'] == 1
            assert result['email'] == self.valid_email
            assert result['username'] == self.valid_username
            
            # Verify repository and verification were called
            mock_repo.find_by_email.assert_called_once_with(self.valid_email)
            mock_verify.assert_called_once_with(self.valid_password, 'hashed_password')
    
    @patch('app.service.auth_service.UserRepository')
    def test_login_user_not_found(self, mock_repo_class):
        """Test login with non-existent user"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        mock_repo.find_by_email.return_value = None
        
        # Test
        with pytest.raises(IncorrectPasswordOrEmailError, match="Incorrect email or password"):
            self.auth_service.login(self.valid_email, self.valid_password)
    
    @patch('app.service.auth_service.UserRepository')
    def test_login_wrong_password(self, mock_repo_class):
        """Test login with wrong password"""
        # Mock repository
        mock_repo = Mock()
        mock_repo_class.return_value = mock_repo
        
        # Mock user
        mock_user = Mock()
        mock_user.hashed_password = 'hashed_password'
        mock_repo.find_by_email.return_value = mock_user
        
        # Mock password verification
        with patch('app.service.auth_service.verify_password') as mock_verify:
            mock_verify.return_value = False
            
            # Test
            with pytest.raises(IncorrectPasswordOrEmailError, match="Incorrect email or password"):
                self.auth_service.login(self.valid_email, self.valid_password)
    
    def test_login_empty_credentials(self):
        """Test login with empty credentials"""
        with pytest.raises(IncorrectPasswordOrEmailError):
            self.auth_service.login('', '')
        
        with pytest.raises(IncorrectPasswordOrEmailError):
            self.auth_service.login(self.valid_email, '')
        
        with pytest.raises(IncorrectPasswordOrEmailError):
            self.auth_service.login('', self.valid_password) 