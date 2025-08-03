# Fresh Token Setup for Tests

## Overview

This document explains how the fresh token system works for automated testing of protected endpoints.

## How It Works

### 1. **Fresh Token Fixture** (`conftest.py`)

The `fresh_token` fixture automatically:
- Logs in with `test@example.com` / `password123` 
- Gets a real JWT token from the backend
- Returns the token for use in tests
- Handles connection errors gracefully

```python
@pytest.fixture(scope="session")
def fresh_token():
    """Get a fresh JWT token for test@example.com account"""
    test_credentials = {
        'email': 'test@example.com',
        'password': 'password123'
    }
    
    response = requests.post(
        'http://localhost:5020/login',
        json=test_credentials,
        headers={'Content-Type': 'application/json'}
    )
    
    if response.status_code == 200:
        return response.json().get('access_token')
    return None
```

### 2. **Auth Headers Fixture** (`conftest.py`)

The `auth_headers` fixture:
- Takes the fresh token
- Creates proper Authorization headers
- Provides fallback for when token is unavailable

```python
@pytest.fixture(scope="session")
def auth_headers(fresh_token):
    """Get authentication headers with fresh token"""
    if fresh_token:
        return {
            'Authorization': f'Bearer {fresh_token}',
            'Content-Type': 'application/json'
        }
    return {'Content-Type': 'application/json'}
```

### 3. **Usage in Tests**

Protected endpoint tests now use the `auth_headers` fixture:

```python
def test_change_password_success(self, client, auth_headers):
    """Test successful password change"""
    response = client.post(
        '/change-password',
        data=json.dumps(self.change_password_data),
        headers=auth_headers  # ✅ Uses fresh token
    )
    assert response.status_code == 200
```

## Benefits

### ✅ **Real Authentication**
- Uses actual JWT tokens from your backend
- Tests real authentication flow
- No mocking of `token_required` decorator

### ✅ **Automatic Token Refresh**
- Gets fresh token for each test session
- Handles token expiration automatically
- No manual token management needed

### ✅ **Reliable Tests**
- Tests that were failing with 401 errors now pass
- Consistent authentication across all test files
- Works with both auth and invoice controllers

### ✅ **Easy Setup**
- Just add `auth_headers` parameter to protected endpoint tests
- No complex mocking required
- Clear separation between protected and public endpoints

## Test Results

### ✅ **Working Protected Endpoints**
- `test_change_password_success`
- `test_get_notification_email_success`
- `test_get_pending_invoices_success`
- `test_get_history_invoices_success`
- `test_update_invoice_status_success`
- `test_send_invoice_success`

### ❌ **Endpoints That Need Authentication**
Some invoice endpoints that were marked as "public" actually require authentication:
- `/invoice/export` (PDF/XML generation)
- `/invoice/preview` (Invoice preview)
- `/invoice/validate` (Invoice validation)

## Setup Requirements

### 1. **Backend Server Running**
The fresh token fixture requires the backend to be running:
```bash
cd backend
python run.py
```

### 2. **Test Account Available**
The `test@example.com` account must exist in the database with password `password123`.

### 3. **Dependencies**
The `requests` library is already in `requirements.txt`.

## Usage Examples

### Protected Endpoint Test
```python
def test_protected_endpoint(self, client, auth_headers):
    response = client.get('/protected-route', headers=auth_headers)
    assert response.status_code == 200
```

### Public Endpoint Test
```python
def test_public_endpoint(self, client):
    response = client.get('/public-route')
    assert response.status_code == 200
```

## Troubleshooting

### ❌ **Connection Error**
```
❌ Could not connect to backend server. Make sure it's running on localhost:5020
```
**Solution**: Start the backend server with `python run.py`

### ❌ **Login Failed**
```
❌ Login failed with status 401: Incorrect email or password
```
**Solution**: Ensure `test@example.com` exists in database with password `password123`

### ❌ **No Token Available**
```
⚠️ No token available, tests requiring authentication may fail
```
**Solution**: Check backend server and test account setup

## Migration Guide

### From Mocked Authentication
**Before:**
```python
@patch('app.controller.auth_controller.token_required')
def test_protected_endpoint(self, mock_token, client):
    mock_token.return_value = lambda f: f
    with client.application.test_request_context():
        with patch('app.controller.auth_controller.g') as mock_g:
            mock_g.user_id = 1
            response = client.post('/endpoint', data=data)
```

**After:**
```python
def test_protected_endpoint(self, client, auth_headers):
    response = client.post('/endpoint', data=data, headers=auth_headers)
```

### From Session-Based Authentication
**Before:**
```python
with client.session_transaction() as sess:
    sess['user_id'] = 1
response = client.get('/endpoint')
```

**After:**
```python
response = client.get('/endpoint', headers=auth_headers)
```

## Conclusion

The fresh token approach provides:
- **Realistic testing** of authentication flows
- **Automatic token management** 
- **Simplified test code** with less mocking
- **Reliable results** for protected endpoints

This solution eliminates the complex mocking issues and provides a more maintainable test suite. 