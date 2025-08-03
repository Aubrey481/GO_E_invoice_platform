# 🧪 Test Suite Documentation

This directory contains comprehensive tests for the Go E-invoice backend application.

## 📁 Test Structure

```
backend/tests/
├── README.md                           # This file
├── __init__.py                         # Python package marker
├── test_auth_controller.py             # Authentication API endpoints
├── test_auth_service.py                # Authentication business logic
├── test_invoice_controller.py          # Invoice API endpoints
├── test_invoice_message_service.py     # Invoice database operations
├── test_invoice_model.py               # Data models and validation
├── test_invoice_service.py             # Invoice business logic
├── test_invoice_utils.py               # Invoice utility functions
├── test_jwt_utils.py                   # JWT authentication utilities
├── test_password_utils.py              # Password hashing and validation
├── test_payment_notification.py        # Email notification integration
├── test_smtp_config.py                 # SMTP configuration testing
└── test_user_repository.py             # User database operations
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment activated
- Dependencies installed: `pip install -r requirements.txt`

### Run All Tests
```bash
cd backend
pytest
```

### Run Specific Test Categories
```bash
# Authentication tests
pytest tests/test_auth_controller.py tests/test_auth_service.py

# Invoice tests
pytest tests/test_invoice_*.py

# Security tests
pytest tests/test_jwt_utils.py tests/test_password_utils.py

# Database tests
pytest tests/test_user_repository.py tests/test_invoice_message_service.py

# Utility tests
pytest tests/test_invoice_utils.py
```

## 📊 Test Categories

### 🔐 Authentication & Authorization
| File | Functions Tested | Test Count |
|------|------------------|------------|
| `test_auth_controller.py` | Login, Signup, Password Change, Email Preferences | 15 |
| `test_auth_service.py` | User Registration, Authentication Logic | 12 |
| `test_jwt_utils.py` | JWT Token Creation, Validation, Decorators | 15 |
| `test_password_utils.py` | Password Hashing, Verification, Email Validation | 20 |

### 📄 Invoice Management
| File | Functions Tested | Test Count |
|------|------------------|------------|
| `test_invoice_controller.py` | API Endpoints, HTTP Responses | 22 |
| `test_invoice_service.py` | Business Logic, PayPal Integration | 8 |
| `test_invoice_message_service.py` | Database Operations, Status Updates | 7 |
| `test_invoice_model.py` | Data Validation, Model Creation | 13 |
| `test_invoice_utils.py` | Data Transformation, Preview Generation | 18 |

### 💾 Database Operations
| File | Functions Tested | Test Count |
|------|------------------|------------|
| `test_user_repository.py` | User CRUD Operations | 15 |
| `test_invoice_message_service.py` | Invoice Database Operations | 7 |

### 📧 Email & Notifications
| File | Functions Tested | Test Count |
|------|------------------|------------|
| `test_payment_notification.py` | Email Notification Integration | 1 |
| `test_smtp_config.py` | SMTP Configuration Testing | 1 |

## 🎯 Running Specific Tests

### Run Individual Test Files
```bash
# Authentication
pytest tests/test_auth_controller.py -v
pytest tests/test_auth_service.py -v

# Invoice functionality
pytest tests/test_invoice_controller.py -v
pytest tests/test_invoice_service.py -v

# Security
pytest tests/test_jwt_utils.py -v
pytest tests/test_password_utils.py -v

# Database
pytest tests/test_user_repository.py -v

# Utilities
pytest tests/test_invoice_utils.py -v
```

### Run Specific Test Functions
```bash
# Run a specific test function
pytest tests/test_auth_controller.py::TestAuthController::test_signup_success -v

# Run multiple specific tests
pytest tests/test_password_utils.py::TestPasswordUtils::test_hash_password_success -v
pytest tests/test_password_utils.py::TestPasswordUtils::test_verify_password_success -v
```

### Run Tests with Coverage
```bash
# Run with coverage report
pytest --cov=app --cov-report=html

# Run with coverage and show missing lines
pytest --cov=app --cov-report=term-missing

# Generate HTML coverage report
pytest --cov=app --cov-report=html
# Then open: backend/htmlcov/index.html
```

## 🔧 Test Configuration

### Pytest Configuration
The tests use the configuration in `backend/pytest.ini`:
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
env_files = .env
```

### Environment Variables
Tests may require environment variables from `.env`:
```bash
# Copy example environment file
cp .env.example .env

# Edit with your test values
PAYPAL_CLIENT_ID=your_test_client_id
PAYPAL_CLIENT_SECRET=your_test_client_secret
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your_test_email@gmail.com
EMAIL_PASSWORD=your_test_app_password
```

## 📋 Test Types

### Unit Tests
- **Purpose**: Test individual functions in isolation
- **Location**: All test files
- **Mocking**: External dependencies (database, APIs)
- **Example**: `test_hash_password_success()`

### Integration Tests
- **Purpose**: Test component interactions
- **Location**: `test_invoice_controller.py`, `test_auth_controller.py`
- **Mocking**: External APIs (PayPal), database
- **Example**: `test_create_draft_invoice_success()`

### Functional Tests
- **Purpose**: Test complete workflows
- **Location**: `test_payment_notification.py`, `test_smtp_config.py`
- **Mocking**: Minimal mocking, test real functionality
- **Example**: `test_payment_notification()`

## 🛠️ Test Utilities

### Mocking Patterns
```python
# Mock external dependencies
@patch('app.service.auth_service.UserRepository')
def test_sign_up_success(self, mock_repo_class):
    # Test implementation
    pass

# Mock database sessions
@patch('app.data_access.user_repository.SessionLocal')
def test_find_by_email_success(self, mock_session_local):
    # Test implementation
    pass
```

### Test Data Setup
```python
def setup_method(self):
    """Setup test data for each test method"""
    self.valid_signup_data = {
        'email': 'test@example.com',
        'username': 'testuser',
        'password': 'password123',
        'confirm_password': 'password123'
    }
```

### Assertion Patterns
```python
# Verify function calls
mock_repo.find_by_email.assert_called_once_with('test@example.com')

# Verify response structure
assert response.status_code == 200
assert data['success'] is True

# Verify exception handling
with pytest.raises(ValidationError, match="Email already registered"):
    auth_service.sign_up(email, username, password, confirm_password)
```

## 🚨 Common Issues & Solutions

### Issue 1: Import Errors
```bash
# Error: ModuleNotFoundError: No module named 'app'
# Solution: Run from backend directory
cd backend
pytest
```

### Issue 2: Database Connection Errors
```bash
# Error: sqlite3.OperationalError: no such table
# Solution: Ensure database is initialized
python scripts/setup_test_users.py
```

### Issue 3: Environment Variable Errors
```bash
# Error: KeyError: 'PAYPAL_CLIENT_ID'
# Solution: Create .env file with test values
cp .env.example .env
# Edit .env with test credentials
```

### Issue 4: Mock Import Errors
```bash
# Error: ImportError: cannot import name 'Mock'
# Solution: Ensure unittest.mock is imported
from unittest.mock import Mock, patch
```

## 📈 Test Coverage Goals

### Current Coverage
- **Total Tests**: 105+ test functions
- **Coverage Areas**: Authentication, Authorization, Invoice Management, Database Operations, Utilities
- **Test Types**: Unit, Integration, Functional

### Coverage Targets
- **Models**: 100% (data validation, business logic)
- **Controllers**: 95% (API endpoints, error handling)
- **Services**: 90% (business logic, external integrations)
- **Repositories**: 95% (database operations)
- **Utilities**: 100% (helper functions)

## 🔍 Debugging Tests

### Verbose Output
```bash
# Show detailed test output
pytest -v

# Show print statements
pytest -s

# Show both verbose and print statements
pytest -v -s
```

### Debug Specific Test
```bash
# Run single test with debug output
pytest tests/test_auth_controller.py::TestAuthController::test_signup_success -v -s

# Run with maximum verbosity
pytest tests/test_auth_controller.py::TestAuthController::test_signup_success -vvv
```

### Test Discovery
```bash
# List all tests without running them
pytest --collect-only

# List tests in specific file
pytest tests/test_auth_controller.py --collect-only
```

## 📝 Adding New Tests

### Test File Naming Convention
```
test_[module_name].py
```

### Test Class Naming Convention
```python
class Test[ClassName]:
    """Test cases for [ClassName]"""
```

### Test Function Naming Convention
```python
def test_[function_name]_[scenario](self):
    """Test [scenario] for [function_name]"""
```

### Example Test Structure
```python
import pytest
from unittest.mock import Mock, patch
from app.service.example_service import ExampleService

class TestExampleService:
    """Test cases for ExampleService"""
    
    def setup_method(self):
        """Setup test data"""
        self.service = ExampleService()
    
    def test_function_success(self):
        """Test successful function execution"""
        # Arrange
        test_data = {"key": "value"}
        
        # Act
        result = self.service.function(test_data)
        
        # Assert
        assert result is not None
        assert result["status"] == "success"
    
    def test_function_error(self):
        """Test function error handling"""
        # Arrange
        invalid_data = None
        
        # Act & Assert
        with pytest.raises(ValueError):
            self.service.function(invalid_data)
```

## 🎯 Best Practices

### 1. Test Organization
- Group related tests in the same class
- Use descriptive test names
- Follow AAA pattern (Arrange, Act, Assert)

### 2. Mocking Strategy
- Mock external dependencies (APIs, databases)
- Don't mock the code you're testing
- Use realistic mock data

### 3. Test Data
- Use consistent test data across tests
- Create helper methods for common setup
- Use factories for complex objects

### 4. Assertions
- Test one thing per test
- Use specific assertions
- Verify both success and error cases

### 5. Documentation
- Document complex test scenarios
- Explain the purpose of each test
- Keep tests readable and maintainable

## 📞 Support

### Getting Help
1. **Check existing tests** for similar patterns
2. **Review pytest documentation** for advanced features
3. **Ask the team** for guidance on complex scenarios

### Reporting Issues
When reporting test issues, include:
- Test file and function name
- Error message and stack trace
- Environment details (Python version, dependencies)
- Steps to reproduce

---

## 🎉 Quick Reference

### Common Commands
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific file
pytest tests/test_auth_controller.py

# Run specific test
pytest tests/test_auth_controller.py::TestAuthController::test_signup_success

# Run with verbose output
pytest -v

# Run with print statements
pytest -s
```

### Test Categories
- **Authentication**: `test_auth_*.py`
- **Invoice**: `test_invoice_*.py`
- **Security**: `test_jwt_*.py`, `test_password_*.py`
- **Database**: `test_*_repository.py`, `test_*_service.py`
- **Utilities**: `test_*_utils.py`

This comprehensive test suite ensures the reliability and quality of the Go E-invoice application! 🚀 