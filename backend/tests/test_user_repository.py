import pytest
from unittest.mock import Mock, patch
from app.data_access.user_repository import UserRepository
from app.models.user_model import User


class TestUserRepository:
    """Test cases for UserRepository"""
    
    def setup_method(self):
        """Setup test data"""
        self.repository = UserRepository()
        self.test_user_data = {
            'email': 'test@example.com',
            'username': 'testuser',
            'hashed_password': 'hashed_password_123',
            'notification_email': 'test@example.com'
        }
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_find_by_email_success(self, mock_session_local):
        """Test finding user by email successfully"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = 'test@example.com'
        mock_user.username = 'testuser'
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        # Test
        result = self.repository.find_by_email('test@example.com')
        
        # Assertions
        assert result is not None
        assert result.id == 1
        assert result.email == 'test@example.com'
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_find_by_email_not_found(self, mock_session_local):
        """Test finding user by email when not found"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Test
        result = self.repository.find_by_email('nonexistent@example.com')
        
        # Assertions
        assert result is None
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_save_user_success(self, mock_session_local):
        """Test saving user successfully"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user creation
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = 'test@example.com'
        mock_user.username = 'testuser'
        mock_user.notification_email = 'test@example.com'
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        # Test
        result = self.repository.save_user('test@example.com', 'testuser', 'hashed_password')
        
        # Assertions
        assert result is not None
        assert result.email == 'test@example.com'
        assert result.username == 'testuser'
        
        # Verify database was called correctly
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
        mock_db.refresh.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_save_user_exception(self, mock_session_local):
        """Test saving user with database exception"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        mock_db.add.side_effect = Exception("Database error")
        
        # Test
        with pytest.raises(Exception, match="Database error"):
            self.repository.save_user('test@example.com', 'testuser', 'hashed_password')
        
        # Verify database was called correctly
        mock_db.add.assert_called_once()
        mock_db.rollback.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_find_by_id_success(self, mock_session_local):
        """Test finding user by ID successfully"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = 'test@example.com'
        mock_user.username = 'testuser'
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        # Test
        result = self.repository.find_by_id(1)
        
        # Assertions
        assert result is not None
        assert result.id == 1
        assert result.email == 'test@example.com'
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_find_by_id_not_found(self, mock_session_local):
        """Test finding user by ID when not found"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Test
        result = self.repository.find_by_id(999)
        
        # Assertions
        assert result is None
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_update_user_success(self, mock_session_local):
        """Test updating user successfully"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = 'test@example.com'
        mock_user.username = 'testuser'
        
        # Mock merge operation to return the same user
        mock_db.merge.return_value = mock_user
        
        # Test
        result = self.repository.update_user(mock_user)
        
        # Assertions
        assert result is not None
        assert result.id == 1
        
        # Verify database was called correctly
        mock_db.merge.assert_called_once_with(mock_user)
        mock_db.commit.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_update_user_exception(self, mock_session_local):
        """Test updating user with database exception"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        mock_db.commit.side_effect = Exception("Database error")
        
        # Mock user
        mock_user = Mock()
        mock_user.id = 1
        
        # Test
        with pytest.raises(Exception, match="Database error"):
            self.repository.update_user(mock_user)
        
        # Verify database was called correctly
        mock_db.commit.assert_called_once()
        mock_db.rollback.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_update_notification_email_success(self, mock_session_local):
        """Test updating notification email successfully"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user
        mock_user = Mock()
        mock_user.id = 1
        mock_user.notification_email = 'new@example.com'
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        # Test
        result = self.repository.update_notification_email(1, 'new@example.com')
        
        # Assertions
        assert result is not None
        assert result.notification_email == 'new@example.com'
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.commit.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_update_notification_email_user_not_found(self, mock_session_local):
        """Test updating notification email when user not found"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Test
        result = self.repository.update_notification_email(999, 'new@example.com')
        
        # Assertions
        assert result is None
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_get_notification_email_success(self, mock_session_local):
        """Test getting notification email successfully"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user
        mock_user = Mock()
        mock_user.notification_email = 'notify@example.com'
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        # Test
        result = self.repository.get_notification_email(1)
        
        # Assertions
        assert result == 'notify@example.com'
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_get_notification_email_user_not_found(self, mock_session_local):
        """Test getting notification email when user not found"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Test
        result = self.repository.get_notification_email(999)
        
        # Assertions
        assert result is None
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    @patch('app.data_access.user_repository.SessionLocal')
    def test_get_notification_email_none(self, mock_session_local):
        """Test getting notification email when it's None"""
        # Mock database session
        mock_db = Mock()
        mock_session_local.return_value = mock_db
        
        # Mock user with None notification email
        mock_user = Mock()
        mock_user.notification_email = None
        mock_db.query.return_value.filter.return_value.first.return_value = mock_user
        
        # Test
        result = self.repository.get_notification_email(1)
        
        # Assertions
        assert result is None
        
        # Verify database was called correctly
        mock_db.query.assert_called_once_with(User)
        mock_db.query.return_value.filter.assert_called_once()
        mock_db.query.return_value.filter.return_value.first.assert_called_once()
    
    def test_repository_initialization(self):
        """Test repository initialization"""
        # Test that repository can be created
        repo = UserRepository()
        assert repo is not None
        # UserRepository doesn't store a db instance, it creates one per method call
        assert isinstance(repo, UserRepository) 