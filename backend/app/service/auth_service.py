# service/auth_service.py
from app.data_access.user_repository import UserRepository
from app.utils.password_utils import hash_password, verify_password, is_valid_email
from app.exceptions import IncorrectPasswordOrEmailError, ValidationError, PasswordTooShortError, InvalidEmailError

class AuthService:
    def __init__(self):
        self.repo = UserRepository()

    def sign_up(self, email, username, password, confirm_password):
        # Check for None values first
        if not email:
            raise ValidationError("Email is required")
        if not username:
            raise ValidationError("Username is required")
        if not password:
            raise ValidationError("Password is required")
        if not confirm_password:
            raise ValidationError("Password confirmation is required")

        if self.repo.find_by_email(email):
            raise ValidationError("Email already registered")
        
        if not is_valid_email(email):
            raise InvalidEmailError()

        if len(username) > 15:
            raise ValidationError("Username must be less than 15 characters")
        
        if len(password) < 6:
            raise PasswordTooShortError()
        
        if password != confirm_password:
            raise ValidationError("Passwords do not match")

        hashed = hash_password(password)
        print(f"DEBUG: AuthService.sign_up - About to save user: {email}")
        user = self.repo.save_user(email, username, hashed)
        print(f"DEBUG: AuthService.sign_up - User saved with ID: {user.id}")
        return {
            "message": "User created successfully", 
            "user_id": user.id,
            "notification_email": user.notification_email,
            "note": "Notification email has been set to your login email by default"
        }
    
    def login(self, email, password):
        if not email:
            raise ValidationError("Email is required")
        if not password:
            raise ValidationError("Password is required")
            
        user = self.repo.find_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise IncorrectPasswordOrEmailError("Incorrect email or password")

        return {
            "message": "Login successful",
            "user_id": user.id,
            "email": user.email,
            "username": user.username
        }