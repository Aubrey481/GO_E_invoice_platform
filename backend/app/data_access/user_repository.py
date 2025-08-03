# data_access/user_repository.py
from app.models.user_model import User
from app.database import SessionLocal

class UserRepository:
    def find_by_email(self, email):
        db = SessionLocal()
        try:
            return db.query(User).filter(User.email == email).first()
        finally:
            db.close()

    def save_user(self, email, username, hashed_password):
        db = SessionLocal()
        try:
            user = User(
                email=email, 
                username=username, 
                hashed_password=hashed_password,
                notification_email=email  # Set notification email to login email by default
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

    def find_by_id(self, user_id):
        db = SessionLocal()
        try:
            return db.query(User).filter(User.id == user_id).first()
        finally:
            db.close()

    def update_user(self, user):
        db = SessionLocal()
        try:
            merged_user = db.merge(user)
            db.commit()
            db.refresh(merged_user)
            return merged_user
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

    def update_notification_email(self, user_id: int, notification_email: str):
        """Update user's notification email"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.notification_email = notification_email
                db.commit()
                db.refresh(user)
            return user
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()

    def get_notification_email(self, user_id: int):
        """Get user's notification email"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            return user.notification_email if user else None
        finally:
            db.close()
