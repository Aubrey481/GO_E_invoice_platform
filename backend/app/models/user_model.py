# models/user_model.py
from sqlalchemy import Column, Integer, String
from app.database import Base

# user sign up model
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    username = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    notification_email = Column(String, nullable=True)  # Email for receiving notifications
    
