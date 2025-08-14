# E-Invoice Backend Testing Guide

This directory contains tests for the E-Invoice backend system. The tests are organized into three main categories: **Unit Tests**, **Integration Tests**, and **End-to-End (E2E) Tests**.

## Quick Start

### Run All Tests
```bash
# From the backend directory
cd backend
python run_tests.py --coverage    # Run all tests with coverage (excluding E2E)
python run_tests.py --all         # Run all tests without coverage (excluding E2E)
```

### Run Tests by Category
```bash
python run_tests.py --unit        # Run only unit tests
python run_tests.py --integration # Run only integration tests
python run_tests.py --e2e         # Run only E2E tests
```

### Run Tests with Coverage by Category
```bash
python run_tests.py --unit --coverage        # Run unit tests with coverage
python run_tests.py --integration --coverage # Run integration tests with coverage
python run_tests.py --coverage               # Run all tests with coverage (excluding E2E)
```

### Run Specific Test File
```bash
python run_tests.py --file test_auth_service.py
```

## 📋 Test Categories

### 🔬 Unit Tests
Unit tests test individual functions, methods, and classes in isolation. They use mocked dependencies and run quickly.


**What Unit Tests Cover:**
- **Models** (`test_*.py` files without "integration" or "e2e" in name)
  - `test_user_model.py` - User model validation and methods
  - `test_invoice_model.py` - Invoice model validation and methods
  - `test_invoice_message_model.py` - Invoice message model validation

- **Services** 
  - `test_auth_service.py` - Authentication service logic
  - `test_invoice_service_integration.py` - Invoice service business logic
  - `test_email_service.py` - Email service functionality
  - `test_auto_refresh_service.py` - Auto-refresh service logic

- **Utilities**
  - `test_password_utils.py` - Password hashing and validation
  - `test_jwt_utils.py` - JWT token generation and validation
  - `test_invoice_utils.py` - Invoice generation utilities

- **Controllers** 
  - `test_auth_controller.py` - Authentication controller endpoints
  - `test_invoice_controller.py` - Invoice controller basic functionality

- **Data Access Layer**
  - `test_user_repository.py` - User repository operations
  - `test_invoice_message_repository.py` - Invoice message repository operations

### Integration Tests
Integration tests test how different components work together, including database interactions and service layer integration.


**What Integration Tests Cover:**
- **Database Integration**
  - `test_integration_database.py` - Database operations and transactions
  - `test_integration_data_access.py` - Repository layer with real database

- **Service Layer Integration**
  - `test_integration_services.py` - Service layer with real dependencies
  - `test_integration_layers.py` - Cross-layer communication

- **Security Integration**
  - `test_integration_security.py` - Authentication and authorization flows

- **Controller Integration**
  - `test_integration_invoice_controller.py` - Full controller request/response cycles

- **Backend-Frontend Integration**
  - `test_backend_frontend_integration.py` - API contract testing

### 🌍 End-to-End (E2E) Tests
E2E tests test the complete system from API endpoints to database, simulating real user workflows.


**What E2E Tests Cover:**
- **Complete User Workflows**
  - `test_e2e_comprehensive.py` - Full invoice lifecycle testing
  - `e2e_database_setup.py` - E2E test database setup

- **Real Database Operations**
  - Complete invoice creation, sending, and payment flows
  - User authentication and session management
  - PayPal integration testing

## 🛠️ Test Configuration

### Environment Variables
- **Unit Tests**: Use in-memory SQLite database
- **Integration Tests**: Use test database with real connections
- **E2E Tests**: Use dedicated E2E database (configured in `e2e.env`)


## 📁 Test File Structure

```
tests/
├── conftest.py                           # Test configuration and fixtures
├── README.md                             # This file
├── e2e_database_setup.py                # E2E database setup
│
├── Unit Tests (Individual Components)
├── test_user_model.py                   # User model tests
├── test_invoice_model.py                # Invoice model tests
├── test_invoice_message_model.py        # Invoice message model tests
├── test_auth_service.py                 # Authentication service tests
├── test_invoice_service_integration.py  # Invoice service tests
├── test_email_service.py                # Email service tests
├── test_auto_refresh_service.py         # Auto-refresh service tests
├── test_password_utils.py               # Password utility tests
├── test_jwt_utils.py                    # JWT utility tests
├── test_invoice_utils.py                # Invoice utility tests
├── test_auth_controller.py              # Auth controller tests
├── test_invoice_controller.py           # Invoice controller tests
├── test_user_repository.py              # User repository tests
├── test_invoice_message_repository.py   # Invoice message repository tests
├── test_config.py                       # Configuration tests
├── test_database_config.py              # Database config tests
├── test_paypal_integration.py           # PayPal integration tests
│
├── Integration Tests (Component Interaction)
├── test_integration_database.py         # Database integration tests
├── test_integration_data_access.py      # Data access integration tests
├── test_integration_services.py         # Service integration tests
├── test_integration_layers.py           # Layer integration tests
├── test_integration_security.py         # Security integration tests
├── test_integration_invoice_controller.py # Controller integration tests
├── test_backend_frontend_integration.py # Frontend integration tests
│
└── E2E Tests (Complete System)
    └── test_e2e_comprehensive.py        # Comprehensive E2E tests
```

## 🧪 Running Tests

### 1. Using run_tests.py

```bash
# From backend directory
cd backend

# Run all tests with coverage (excluding E2E)
python run_tests.py --coverage

# Run specific test categories
python run_tests.py --unit
python run_tests.py --integration
python run_tests.py --e2e

# Run all tests without coverage
python run_tests.py --all

# Run specific test file
python run_tests.py --file test_auth_service.py
```

### 2. Using pytest directly

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/ -v -m unit
python -m pytest tests/ -v -m integration
python -m pytest tests/ -v -m e2e

# Run specific test file
python -m pytest tests/test_auth_service.py -v

# Run tests with coverage
python -m pytest tests/ -v --cov=app --cov-report=term-missing

# Run tests matching pattern
python -m pytest tests/ -v -k "auth"
```

### 3. Running Individual Test Files

```bash
# Run specific test file
python -m pytest tests/test_auth_service.py -v

# Run specific test class
python -m pytest tests/test_auth_service.py::TestAuthService -v

# Run specific test method
python -m pytest tests/test_auth_service.py::TestAuthService::test_login_success -v
```

## 📊 Test Coverage

### Coverage
- **Unit Tests**: 63.51% coverage
- **Integration Tests**: 47.72% coverage
- **Overall Coverage**: 66.53% coverage

### Generate Coverage Report
```bash
# Generate HTML coverage report
python -m pytest tests/ --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```
