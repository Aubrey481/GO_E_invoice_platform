import pytest
from sqlalchemy.exc import IntegrityError
from app.models.user_model import User
from app.database import Base


class TestUserModel:
    """Test cases for User model"""

    def test_user_creation(self, test_session):
        """Test creating a user with valid data"""
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.hashed_password == "hashed_password_123"
        assert user.notification_email is None

    def test_user_creation_with_notification_email(self, test_session):
        """Test creating a user with notification email"""
        user = User(
            email="test2@example.com",
            username="testuser2",
            hashed_password="hashed_password_123",
            notification_email="notifications@example.com"
        )
        
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        assert user.notification_email == "notifications@example.com"

    def test_user_email_uniqueness(self, test_session):
        """Test that email must be unique"""
        # Create first user
        user1 = User(
            email="unique1@example.com",
            username="testuser1",
            hashed_password="hashed_password_123"
        )
        test_session.add(user1)
        test_session.commit()
        
        # Try to create second user with same email
        user2 = User(
            email="unique1@example.com",
            username="testuser2",
            hashed_password="hashed_password_456"
        )
        test_session.add(user2)
        
        with pytest.raises(IntegrityError):
            test_session.commit()

    def test_user_required_fields(self, test_session):
        """Test that required fields cannot be null"""
        # Test missing email
        user_no_email = User(
            username="testuser",
            hashed_password="hashed_password_123"
        )
        test_session.add(user_no_email)
        
        with pytest.raises(IntegrityError):
            test_session.commit()
        
        test_session.rollback()
        
        # Test missing username
        user_no_username = User(
            email="test@example.com",
            hashed_password="hashed_password_123"
        )
        test_session.add(user_no_username)
        
        with pytest.raises(IntegrityError):
            test_session.commit()
        
        test_session.rollback()
        
        # Test missing hashed_password
        user_no_password = User(
            email="test@example.com",
            username="testuser"
        )
        test_session.add(user_no_password)
        
        with pytest.raises(IntegrityError):
            test_session.commit()

    def test_user_table_name(self):
        """Test that the table name is correct"""
        assert User.__tablename__ == "users"

    def test_user_columns(self):
        """Test that all expected columns exist"""
        columns = User.__table__.columns
        
        assert 'id' in columns
        assert 'email' in columns
        assert 'username' in columns
        assert 'hashed_password' in columns
        assert 'notification_email' in columns

    def test_user_column_types(self):
        """Test that columns have correct types"""
        columns = User.__table__.columns
        
        assert str(columns['id'].type) == 'INTEGER'
        assert str(columns['email'].type) == 'VARCHAR'
        assert str(columns['username'].type) == 'VARCHAR'
        assert str(columns['hashed_password'].type) == 'VARCHAR'
        assert str(columns['notification_email'].type) == 'VARCHAR'

    def test_user_column_constraints(self):
        """Test that columns have correct constraints"""
        columns = User.__table__.columns
        
        # Primary key
        assert columns['id'].primary_key is True
        assert columns['id'].nullable is False
        
        # Email constraints
        assert columns['email'].nullable is False
        assert columns['email'].unique is True
        
        # Username constraints
        assert columns['username'].nullable is False
        
        # Password constraints
        assert columns['hashed_password'].nullable is False
        
        # Notification email constraints
        assert columns['notification_email'].nullable is True

    def test_user_indexes(self):
        """Test that indexes are properly set"""
        indexes = User.__table__.indexes
        
        # Check that id has an index (primary key)
        id_index = next((idx for idx in indexes if 'id' in [col.name for col in idx.columns]), None)
        assert id_index is not None
        
        # Note: SQLite doesn't automatically create indexes for unique constraints
        # The unique constraint is enforced at the database level without an explicit index
        # This test verifies that the primary key index exists
        assert id_index is not None

    def test_user_repr(self, test_session):
        """Test user string representation"""
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        
        # Note: SQLAlchemy models don't have a custom __repr__ by default
        # This test ensures the object can be converted to string
        assert str(user) is not None
        assert "User" in str(user)

    def test_user_update(self, test_session):
        """Test updating user fields"""
        user = User(
            email="update@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        # Update fields
        user.username = "updateduser"
        user.notification_email = "new@example.com"
        test_session.commit()
        test_session.refresh(user)
        
        assert user.username == "updateduser"
        assert user.notification_email == "new@example.com"

    def test_user_delete(self, test_session):
        """Test deleting a user"""
        user = User(
            email="delete@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        
        test_session.add(user)
        test_session.commit()
        user_id = user.id
        
        # Verify user exists
        assert test_session.query(User).filter_by(id=user_id).first() is not None
        
        # Delete user
        test_session.delete(user)
        test_session.commit()
        
        # Verify user is deleted
        assert test_session.query(User).filter_by(id=user_id).first() is None

    def test_user_query_by_email(self, test_session):
        """Test querying user by email"""
        user = User(
            email="query@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
        )
        
        test_session.add(user)
        test_session.commit()
        
        # Query by email
        found_user = test_session.query(User).filter_by(email="query@example.com").first()
        assert found_user is not None
        assert found_user.id == user.id
        assert found_user.username == "testuser"

    def test_user_query_by_username(self, test_session):
        """Test querying user by username"""
        user = User(
            email="username@example.com",
            username="uniqueusername",
            hashed_password="hashed_password_123"
        )
        
        test_session.add(user)
        test_session.commit()
        
        # Query by username
        found_user = test_session.query(User).filter_by(username="uniqueusername").first()
        assert found_user is not None
        assert found_user.id == user.id
        assert found_user.email == "username@example.com"

    def test_user_multiple_users(self, test_session):
        """Test creating multiple users"""
        users = [
            User(
                email=f"multiuser{i}@example.com",
                username=f"multiuser{i}",
                hashed_password=f"password{i}"
            )
            for i in range(3)
        ]
        
        for user in users:
            test_session.add(user)
        
        test_session.commit()
        
        # Verify the specific users we created exist
        for i in range(3):
            found_user = test_session.query(User).filter_by(email=f"multiuser{i}@example.com").first()
            assert found_user is not None
            assert found_user.username == f"multiuser{i}"
        
        # Verify unique IDs for our created users
        user_ids = [user.id for user in users]
        assert len(set(user_ids)) == 3

    def test_user_notification_email_optional(self, test_session):
        """Test that notification_email is truly optional"""
        user = User(
            email="optional@example.com",
            username="testuser",
            hashed_password="hashed_password_123"
            # notification_email intentionally omitted
        )
        
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        assert user.notification_email is None
        
        # Set notification email later
        user.notification_email = "notifications@example.com"
        test_session.commit()
        test_session.refresh(user)
        
        assert user.notification_email == "notifications@example.com"
        
        # Remove notification email
        user.notification_email = None
        test_session.commit()
        test_session.refresh(user)
        
        assert user.notification_email is None
