# data_access/user_repository.py
from app.models.user_model import User
from app.database import get_current_session

class UserRepository:
    def __init__(self, db=None):
        self.db = db or get_current_session()
    
    def find_by_email(self, email):
        # Always use the instance's db session
        return self.db.query(User).filter(User.email == email).first()

    def save_user(self, email, username, hashed_password):
        try:
            user = User(
                email=email, 
                username=username, 
                hashed_password=hashed_password,
                notification_email=email  # Set notification email to login email by default
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise e

    def find_by_id(self, user_id):
        return self.db.query(User).filter(User.id == user_id).first()

    def update_user_object(self, user):
        # Update a user object directly (for internal use)
        try:
            merged_user = self.db.merge(user)
            self.db.commit()
            self.db.refresh(merged_user)
            return merged_user
        except Exception as e:
            self.db.rollback()
            raise e

    def update_notification_email(self, user_id: int, notification_email: str):
        #Update user's notification email
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if user:
                user.notification_email = notification_email
                self.db.commit()
                self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise e

    def get_notification_email(self, user_id: int):
        user = self.db.query(User).filter(User.id == user_id).first()
        return user.notification_email if user else None

    def find_by_username(self, username):
        return self.db.query(User).filter(User.username == username).first()

    def get_all_users(self):
        return self.db.query(User).all()

    def update_user(self, user_id, update_data):
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if user:
                for key, value in update_data.items():
                    if hasattr(user, key):
                        setattr(user, key, value)
                self.db.commit()
                self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise e
    
    def delete_user(self, user_id):
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if user:
                self.db.delete(user)
                self.db.commit()
                return True
            return False
        except Exception as e:
            self.db.rollback()
            raise e
    
    def __del__(self):
        # Close the session if it's not None
        if hasattr(self, 'db') and self.db is not None:
            self.db.close()
