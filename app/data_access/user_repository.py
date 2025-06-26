# data_access/user_repository.py
from app.models.user_model import User
from app.database import SessionLocal

class UserRepository:
    def find_by_email(self, email):
        db = SessionLocal()
        return db.query(User).filter(User.email == email).first()

    def save_user(self, email, username, hashed_password):
        db = SessionLocal()
        user = User(email=email, username=username, hashed_password=hashed_password)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
