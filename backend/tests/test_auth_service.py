import pytest
from unittest.mock import patch, MagicMock
from app.service.auth_service import AuthService
from app.exceptions import (
    IncorrectPasswordOrEmailError, 
    ValidationError, 
    PasswordTooShortError, 
    InvalidEmailError
)


class TestAuthService:
    """Test cases for AuthService"""
    
    @pytest.fixture
    def auth_service(self):
        """Create AuthService instance for testing"""
        return AuthService()
    
    @pytest.fixture
    def mock_user_repository(self):
        """Mock user repository"""
        with patch('app.service.auth_service.UserRepository') as mock:
            yield mock
    
    @pytest.fixture
    def mock_password_utils(self):
        """Mock password utilities"""
        with patch('app.service.auth_service.hash_password') as mock_hash, \
             patch('app.service.auth_service.verify_password') as mock_verify, \
             patch('app.service.auth_service.is_valid_email') as mock_valid_email:
            yield mock_hash, mock_verify, mock_valid_email
    
    @pytest.fixture
    def sample_user_data(self):
        """Sample user data for testing"""
        return {
            "id": 1,
            "email": "test@example.com",
            "username": "testuser",
            "hashed_password": "hashed_password_123",
            "notification_email": "test@example.com"
        }

    def test_sign_up_success(self, auth_service, mock_user_repository, mock_password_utils):
        """Test successful user signup"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        
        # Patch the instance attribute
        auth_service.repo = mock_repo_instance
        
        mock_valid_email.return_value = True
        mock_hash.return_value = "hashed_password_123"
        mock_repo_instance.find_by_email.return_value = None
        mock_repo_instance.save_user.return_value = MagicMock(
            id=1, notification_email="test@example.com"
        )
        
        # Act
        result = auth_service.sign_up(
            email="test@example.com",
            username="testuser",
            password="password123",
            confirm_password="password123"
        )
        
        # Assert
        assert result["message"] == "User created successfully"
        assert result["user_id"] == 1
        assert result["notification_email"] == "test@example.com"
        assert "note" in result
        mock_repo_instance.find_by_email.assert_called_once_with("test@example.com")
        mock_repo_instance.save_user.assert_called_once()
        mock_hash.assert_called_once_with("password123")

    def test_sign_up_missing_email(self, auth_service):
        """Test signup with missing email"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Email is required"):
            auth_service.sign_up(
                email=None,
                username="testuser",
                password="password123",
                confirm_password="password123"
            )

    def test_sign_up_missing_username(self, auth_service):
        """Test signup with missing username"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Username is required"):
            auth_service.sign_up(
                email="test@example.com",
                username=None,
                password="password123",
                confirm_password="password123"
            )

    def test_sign_up_missing_password(self, auth_service):
        """Test signup with missing password"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Password is required"):
            auth_service.sign_up(
                email="test@example.com",
                username="testuser",
                password=None,
                confirm_password="password123"
            )

    def test_sign_up_missing_confirm_password(self, auth_service):
        """Test signup with missing confirm password"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Password confirmation is required"):
            auth_service.sign_up(
                email="test@example.com",
                username="testuser",
                password="password123",
                confirm_password=None
            )

    def test_sign_up_email_already_registered(self, auth_service, mock_user_repository):
        """Test signup with already registered email"""
        # Arrange
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        mock_repo_instance.find_by_email.return_value = MagicMock()
        
        # Act & Assert
        with pytest.raises(ValidationError, match="Email already registered"):
            auth_service.sign_up(
                email="existing@example.com",
                username="testuser",
                password="password123",
                confirm_password="password123"
            )

    def test_sign_up_invalid_email(self, auth_service, mock_user_repository, mock_password_utils):
        """Test signup with invalid email format"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_repo_instance.find_by_email.return_value = None
        mock_valid_email.return_value = False
        
        # Act & Assert
        with pytest.raises(InvalidEmailError):
            auth_service.sign_up(
                email="invalid-email",
                username="testuser",
                password="password123",
                confirm_password="password123"
            )

    def test_sign_up_username_too_long(self, auth_service, mock_user_repository, mock_password_utils):
        """Test signup with username too long"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_repo_instance.find_by_email.return_value = None
        mock_valid_email.return_value = True
        
        # Act & Assert
        with pytest.raises(ValidationError, match="Username must be less than 15 characters"):
            auth_service.sign_up(
                email="test@example.com",
                username="verylongusername123",
                password="password123",
                confirm_password="password123"
            )

    def test_sign_up_password_too_short(self, auth_service, mock_user_repository, mock_password_utils):
        """Test signup with password too short"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_repo_instance.find_by_email.return_value = None
        mock_valid_email.return_value = True
        
        # Act & Assert
        with pytest.raises(PasswordTooShortError):
            auth_service.sign_up(
                email="test@example.com",
                username="testuser",
                password="123",
                confirm_password="123"
            )

    def test_sign_up_passwords_dont_match(self, auth_service, mock_user_repository, mock_password_utils):
        """Test signup with mismatched passwords"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_repo_instance.find_by_email.return_value = None
        mock_valid_email.return_value = True
        
        # Act & Assert
        with pytest.raises(ValidationError, match="Passwords do not match"):
            auth_service.sign_up(
                email="test@example.com",
                username="testuser",
                password="password123",
                confirm_password="differentpassword"
            )

    def test_login_success(self, auth_service, mock_user_repository, mock_password_utils):
        """Test successful login"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_user = MagicMock(
            id=1,
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        mock_repo_instance.find_by_email.return_value = mock_user
        mock_verify.return_value = True
        
        # Act
        result = auth_service.login(
            email="test@example.com",
            password="password123"
        )
        
        # Assert
        assert result["message"] == "Login successful"
        assert result["user_id"] == 1
        assert result["email"] == "test@example.com"
        assert result["username"] == "testuser"
        mock_repo_instance.find_by_email.assert_called_once_with("test@example.com")
        mock_verify.assert_called_once_with("password123", "hashed_password_123")

    def test_login_missing_email(self, auth_service):
        """Test login with missing email"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Email is required"):
            auth_service.login(email=None, password="password123")

    def test_login_missing_password(self, auth_service):
        """Test login with missing password"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Password is required"):
            auth_service.login(email="test@example.com", password=None)

    def test_login_user_not_found(self, auth_service, mock_user_repository):
        """Test login with non-existent user"""
        # Arrange
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        mock_repo_instance.find_by_email.return_value = None
        
        # Act & Assert
        with pytest.raises(IncorrectPasswordOrEmailError, match="Incorrect email or password"):
            auth_service.login(
                email="nonexistent@example.com",
                password="password123"
            )

    def test_login_incorrect_password(self, auth_service, mock_user_repository, mock_password_utils):
        """Test login with incorrect password"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_user = MagicMock(
            id=1,
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        mock_repo_instance.find_by_email.return_value = mock_user
        mock_verify.return_value = False
        
        # Act & Assert
        with pytest.raises(IncorrectPasswordOrEmailError, match="Incorrect email or password"):
            auth_service.login(
                email="test@example.com",
                password="wrongpassword"
            )

    def test_sign_up_edge_case_empty_strings(self, auth_service):
        """Test signup with empty string inputs"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Email is required"):
            auth_service.sign_up(
                email="",
                username="testuser",
                password="password123",
                confirm_password="password123"
            )

    def test_login_edge_case_empty_strings(self, auth_service):
        """Test login with empty string inputs"""
        # Act & Assert
        with pytest.raises(ValidationError, match="Email is required"):
            auth_service.login(email="", password="password123")

    def test_sign_up_username_exactly_15_chars(self, auth_service, mock_user_repository, mock_password_utils):
        """Test signup with username exactly 15 characters (should pass)"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_repo_instance.find_by_email.return_value = None
        mock_valid_email.return_value = True
        mock_hash.return_value = "hashed_password_123"
        mock_repo_instance.save_user.return_value = MagicMock(
            id=1, notification_email="test@example.com"
        )
        
        # Act
        result = auth_service.sign_up(
            email="test@example.com",
            username="123456789012345",  # Exactly 15 characters
            password="password123",
            confirm_password="password123"
        )
        
        # Assert
        assert result["message"] == "User created successfully"

    def test_sign_up_password_exactly_6_chars(self, auth_service, mock_user_repository, mock_password_utils):
        """Test signup with password exactly 6 characters (should pass)"""
        # Arrange
        mock_hash, mock_verify, mock_valid_email = mock_password_utils
        mock_repo_instance = MagicMock()
        auth_service.repo = mock_repo_instance
        
        mock_repo_instance.find_by_email.return_value = None
        mock_valid_email.return_value = True
        mock_hash.return_value = "hashed_password_123"
        mock_repo_instance.save_user.return_value = MagicMock(
            id=1, notification_email="test@example.com"
        )
        
        # Act
        result = auth_service.sign_up(
            email="test@example.com",
            username="testuser",
            password="123456",  # Exactly 6 characters
            confirm_password="123456"
        )
        
        # Assert
        assert result["message"] == "User created successfully"
