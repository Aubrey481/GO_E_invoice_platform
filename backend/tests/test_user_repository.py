import pytest
from unittest.mock import MagicMock, patch, Mock
from app.data_access.user_repository import UserRepository
from app.models.user_model import User
from app.database import SessionLocal


class TestUserRepository:
    """Test cases for UserRepository class"""

    @pytest.fixture
    def mock_session(self):
        """Create a mock database session"""
        session = MagicMock()
        session.query.return_value = session
        session.filter.return_value = session
        session.first.return_value = None
        session.add.return_value = None
        session.commit.return_value = None
        session.rollback.return_value = None
        session.refresh.return_value = None
        session.close.return_value = None
        session.merge.return_value = None
        session.delete.return_value = None
        return session

    @pytest.fixture
    def user_repository(self, mock_session):
        """Create UserRepository instance with mocked session"""
        # Create UserRepository with the mock session directly
        return UserRepository(db=mock_session)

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

    @pytest.fixture
    def mock_user(self, sample_user_data):
        """Create a mock User object"""
        user = MagicMock(spec=User)
        user.id = sample_user_data["id"]
        user.email = sample_user_data["email"]
        user.username = sample_user_data["username"]
        user.hashed_password = sample_user_data["hashed_password"]
        user.notification_email = sample_user_data["notification_email"]
        return user

    def test_find_by_email_success(self, user_repository, mock_session, mock_user):
        """Test successful user lookup by email"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        result = user_repository.find_by_email("test@example.com")
        
        # Verify results
        assert result == mock_user
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_find_by_email_not_found(self, user_repository, mock_session):
        """Test user lookup by email when user doesn't exist"""
        # Setup mock to return None
        mock_session.first.return_value = None
        
        # Execute method
        result = user_repository.find_by_email("nonexistent@example.com")
        
        # Verify results
        assert result is None
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_find_by_email_exception_handling(self, user_repository, mock_session):
        """Test that database session is closed even when exception occurs"""
        # Setup mock to raise exception during query
        mock_session.filter.side_effect = Exception("Database error")
        
        # Execute method and verify exception is raised
        with pytest.raises(Exception, match="Database error"):
            user_repository.find_by_email("test@example.com")

    def test_save_user_success(self, user_repository, mock_session, sample_user_data):
        """Test successful user creation"""
        with patch('app.data_access.user_repository.User') as mock_user_class:
            # Setup mock user object
            mock_user = MagicMock()
            mock_user_class.return_value = mock_user
            
            # Execute method
            result = user_repository.save_user(
                email=sample_user_data["email"],
                username=sample_user_data["username"],
                hashed_password=sample_user_data["hashed_password"]
            )
            
            # Verify results
            assert result == mock_user
            mock_user_class.assert_called_once_with(
                email=sample_user_data["email"],
                username=sample_user_data["username"],
                hashed_password=sample_user_data["hashed_password"],
                notification_email=sample_user_data["email"]
            )
            mock_session.add.assert_called_once_with(mock_user)
            mock_session.commit.assert_called_once()
            mock_session.refresh.assert_called_once_with(mock_user)

    def test_save_user_exception_rollback(self, user_repository, mock_session, sample_user_data):
        """Test that rollback occurs when exception happens during user creation"""
        with patch('app.data_access.user_repository.User') as mock_user_class:
            # Setup mock user object
            mock_user = MagicMock()
            mock_user_class.return_value = mock_user
            
            # Setup mock to raise exception during commit
            mock_session.commit.side_effect = Exception("Commit failed")
            
            # Execute method and verify exception is raised
            with pytest.raises(Exception, match="Commit failed"):
                user_repository.save_user(
                    email=sample_user_data["email"],
                    username=sample_user_data["username"],
                    hashed_password=sample_user_data["hashed_password"]
                )
            
            # Verify rollback was called
            mock_session.rollback.assert_called_once()

    def test_find_by_id_success(self, user_repository, mock_session, mock_user):
        """Test successful user lookup by ID"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        result = user_repository.find_by_id(1)
        
        # Verify results
        assert result == mock_user
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_find_by_id_not_found(self, user_repository, mock_session):
        """Test user lookup by ID when user doesn't exist"""
        # Setup mock to return None
        mock_session.first.return_value = None
        
        # Execute method
        result = user_repository.find_by_id(999)
        
        # Verify results
        assert result is None
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_update_user_success(self, user_repository, mock_session, mock_user):
        """Test successful user update"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        update_data = {"username": "newusername", "email": "new@example.com"}
        result = user_repository.update_user(1, update_data)
        
        # Verify results
        assert result == mock_user
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()
        mock_session.commit.assert_called_once()
        mock_session.refresh.assert_called_once_with(mock_user)

    def test_update_user_exception_rollback(self, user_repository, mock_session, mock_user):
        """Test that rollback occurs when exception happens during user update"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Setup mock to raise exception during commit
        mock_session.commit.side_effect = Exception("Update failed")
        
        # Execute method and verify exception is raised
        with pytest.raises(Exception, match="Update failed"):
            user_repository.update_user(1, {"username": "newusername"})
        
        # Verify rollback was called
        mock_session.rollback.assert_called_once()

    def test_update_notification_email_success(self, user_repository, mock_session, mock_user):
        """Test successful notification email update"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        result = user_repository.update_notification_email(1, "new@example.com")
        
        # Verify results
        assert result == mock_user
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()
        mock_session.commit.assert_called_once()
        mock_session.refresh.assert_called_once_with(mock_user)

    def test_update_notification_email_user_not_found(self, user_repository, mock_session):
        """Test notification email update when user doesn't exist"""
        # Setup mock to return None
        mock_session.first.return_value = None
        
        # Execute method
        result = user_repository.update_notification_email(999, "new@example.com")
        
        # Verify results
        assert result is None
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_update_notification_email_exception_rollback(self, user_repository, mock_session, mock_user):
        """Test that rollback occurs when exception happens during notification email update"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Setup mock to raise exception during commit
        mock_session.commit.side_effect = Exception("Update failed")
        
        # Execute method and verify exception is raised
        with pytest.raises(Exception, match="Update failed"):
            user_repository.update_notification_email(1, "new@example.com")
        
        # Verify rollback was called
        mock_session.rollback.assert_called_once()

    def test_get_notification_email_success(self, user_repository, mock_session, mock_user):
        """Test successful notification email retrieval"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        result = user_repository.get_notification_email(1)
        
        # Verify results
        assert result == "test@example.com"
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_get_notification_email_user_not_found(self, user_repository, mock_session):
        """Test notification email retrieval when user doesn't exist"""
        # Setup mock to return None
        mock_session.first.return_value = None
        
        # Execute method
        result = user_repository.get_notification_email(999)
        
        # Verify results
        assert result is None
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_get_notification_email_none_value(self, user_repository, mock_session):
        """Test notification email retrieval when user has no notification email"""
        # Create user without notification email
        user_without_notification = MagicMock()
        user_without_notification.notification_email = None
        mock_session.first.return_value = user_without_notification
        
        # Execute method
        result = user_repository.get_notification_email(1)
        
        # Verify results
        assert result is None
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_find_by_username_success(self, user_repository, mock_session, mock_user):
        """Test successful user lookup by username"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        result = user_repository.find_by_username("testuser")
        
        # Verify results
        assert result == mock_user
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()

    def test_get_all_users_success(self, user_repository, mock_session, mock_user):
        """Test successful retrieval of all users"""
        # Setup mock to return list of users
        mock_session.all.return_value = [mock_user]
        
        # Execute method
        result = user_repository.get_all_users()
        
        # Verify results
        assert result == [mock_user]
        mock_session.query.assert_called_once_with(User)
        mock_session.all.assert_called_once()

    def test_delete_user_success(self, user_repository, mock_session, mock_user):
        """Test successful user deletion"""
        # Setup mock to return our user
        mock_session.first.return_value = mock_user
        
        # Execute method
        result = user_repository.delete_user(1)
        
        # Verify results
        assert result is True
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()
        mock_session.delete.assert_called_once_with(mock_user)
        mock_session.commit.assert_called_once()

    def test_delete_user_not_found(self, user_repository, mock_session):
        """Test user deletion when user doesn't exist"""
        # Setup mock to return None
        mock_session.first.return_value = None
        
        # Execute method
        result = user_repository.delete_user(999)
        
        # Verify results
        assert result is False
        mock_session.query.assert_called_once_with(User)
        mock_session.filter.assert_called_once()
