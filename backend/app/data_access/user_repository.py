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
            user = User(email=email, username=username, hashed_password=hashed_password)
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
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
        finally:
            db.close()
