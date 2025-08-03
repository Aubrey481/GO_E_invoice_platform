import pytest
import requests
import json
from flask import Flask
from app.controller.auth_controller import auth_bp
from app.controller.invoice_controller import invoice_bp


@pytest.fixture(scope="session")
def app():
    """Create Flask app for testing"""
    app = Flask(__name__)
    app.register_blueprint(auth_bp)
    app.register_blueprint(invoice_bp, url_prefix='/invoice')
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test'
    return app


@pytest.fixture(scope="session")
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope="session")
def fresh_token():
    """
    Get a fresh JWT token for test@example.com account.
    This token will be used across all test files that need authentication.
    
    Returns:
        str: Fresh JWT token for test@example.com
    """
    # Test account credentials
    test_credentials = {
        'email': 'test@example.com',
        'password': 'password123'
    }
    
    try:
        # Make a real login request to get a fresh token
        response = requests.post(
            'http://localhost:5020/login',
            json=test_credentials,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            if token:
                print(f"✅ Successfully obtained fresh token for {test_credentials['email']}")
                return token
            else:
                print(f"❌ No token found in response: {data}")
                return None
        else:
            print(f"❌ Login failed with status {response.status_code}: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend server. Make sure it's running on localhost:5020")
        print("💡 You can start the backend with: python run.py")
        return None
    except Exception as e:
        print(f"❌ Error getting fresh token: {e}")
        return None


@pytest.fixture(scope="session")
def auth_headers(fresh_token):
    """
    Get authentication headers with fresh token.
    
    Args:
        fresh_token: JWT token from fresh_token fixture
        
    Returns:
        dict: Headers with Authorization Bearer token
    """
    if fresh_token:
        return {
            'Authorization': f'Bearer {fresh_token}',
            'Content-Type': 'application/json'
        }
    else:
        print("⚠️ No token available, tests requiring authentication may fail")
        return {'Content-Type': 'application/json'}


@pytest.fixture(scope="session")
def test_user_data():
    """
    Test user data for consistent testing.
    
    Returns:
        dict: Test user information
    """
    return {
        'email': 'test@example.com',
        'username': 'testuser',
        'password': 'password123',
        'notification_email': 'test@example.com'
    }


def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "auth_required: mark test as requiring authentication"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )


def pytest_collection_modifyitems(config, items):
    """Automatically mark tests that need authentication"""
    for item in items:
        # Mark tests that use auth_headers or fresh_token fixtures
        if 'auth_headers' in item.fixturenames or 'fresh_token' in item.fixturenames:
            item.add_marker(pytest.mark.auth_required)
        
        # Mark tests that make real HTTP requests as integration tests
        if 'fresh_token' in item.fixturenames:
            item.add_marker(pytest.mark.integration) 