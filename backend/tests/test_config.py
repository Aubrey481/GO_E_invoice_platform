"""
Test configuration for integration tests with mocked external services
"""
import os
from typing import Dict, Optional
from contextlib import contextmanager

class TestConfig:
    """Configuration class for integration tests"""
    
    # Test Settings
    ENABLE_MOCKED_TESTS: bool = True
    TEST_TIMEOUT: int = 30  # seconds
    
    # Database Configuration
    TEST_DATABASE_URL: str = "sqlite:///:memory:"
    
    @classmethod
    def load_from_env(cls) -> 'TestConfig':
        """Load configuration from environment variables"""
        config = cls()
        
        # Test flags
        config.ENABLE_MOCKED_TESTS = os.getenv('ENABLE_MOCKED_TESTS', 'true').lower() == 'true'
        
        return config
    
    @classmethod
    def setup_test_environment(cls) -> None:
        """Set up test environment variables"""
        config = cls.load_from_env()
        
        # Set default values for required environment variables
        os.environ.setdefault('PAYPAL_CLIENT_ID', 'mock_client_id')
        os.environ.setdefault('PAYPAL_CLIENT_SECRET', 'mock_client_secret')
        os.environ.setdefault('SMTP_SERVER', 'mock.smtp.com')
        os.environ.setdefault('SMTP_PORT', '587')
        os.environ.setdefault('SMTP_USERNAME', 'mock@example.com')
        os.environ.setdefault('SMTP_PASSWORD', 'mock_password')
        
        print("🔧 Setting up mocked integration test environment...")
        print("✅ PayPal API integration mocked")
        print("✅ Email service integration mocked")
        print("✅ Real database and business logic enabled")
        print("🚀 Mocked integration test environment ready")

    @classmethod
    @contextmanager
    def test_environment_context(cls):
        """Context manager for test environment that doesn't pollute global state"""
        # Store original values
        original_env = {}
        env_vars = {
            'PAYPAL_CLIENT_ID': 'mock_client_id',
            'PAYPAL_CLIENT_SECRET': 'mock_client_secret',
            'SMTP_SERVER': 'mock.smtp.com',
            'SMTP_PORT': '587',
            'SMTP_USERNAME': 'mock@example.com',
            'SMTP_PASSWORD': 'mock_password'
        }
        
        # Store original values and set new ones
        for key, value in env_vars.items():
            original_env[key] = os.environ.get(key)
            os.environ[key] = value
        
        try:
            print("🔧 Setting up mocked integration test environment...")
            print("✅ PayPal API integration mocked")
            print("✅ Email service integration mocked")
            print("✅ Real database and business logic enabled")
            print("🚀 Mocked integration test environment ready")
            yield
        finally:
            # Restore original values
            for key, original_value in original_env.items():
                if original_value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = original_value
            print("🧹 Cleaned up test environment")


def setup_integration_test_environment():
    """Set up the environment for integration tests"""
    TestConfig.setup_test_environment()

def get_test_environment_context():
    """Get a context manager for test environment"""
    return TestConfig.test_environment_context()
