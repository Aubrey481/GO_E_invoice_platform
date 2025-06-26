class AppError(Exception):
    def __init__(self, message, status_code=400, error_type="AppError"):
        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        super().__init__(message)
    
# The form of error message
# {
#   "error": {
#     "type": "UserNotFoundError",
#     "message": "No user registered with this email"
#   }
# }

# login error
class IncorrectPasswordOrEmailError(AppError):
    def __init__(self, message="Incorrect user or password"):
        super().__init__(message, status_code=401, error_type="IncorrectPasswordOrEmailError")

# sign up error
class ValidationError(AppError):
    def __init__(self, message="Invalid input"):
        super().__init__(message, status_code=400, error_type="ValidationError")

class InvalidEmailError(AppError):
    def __init__(self, message="Invalid email format"):
        super().__init__(message, status_code=400, error_type="InvalidEmailError")

class PasswordTooShortError(AppError):
    def __init__(self, message="Password must be at least 6 characters"):
        super().__init__(message, status_code=400, error_type="PasswordTooShortError")

