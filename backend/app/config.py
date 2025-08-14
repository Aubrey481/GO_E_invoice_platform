import os
from typing import Dict, Optional

class Config:
    """Base configuration class"""
    
    # Database Configuration
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'sqlite:///./e_invoice.db')
    
    # JWT Configuration
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY', 'your-secret-key-here')
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', '30'))
    
    # PayPal Configuration
    PAYPAL_CLIENT_ID: str = os.getenv('PAYPAL_CLIENT_ID', '')
    PAYPAL_CLIENT_SECRET: str = os.getenv('PAYPAL_CLIENT_SECRET', '')
    PAYPAL_BASE_URL: str = os.getenv('PAYPAL_BASE_URL', 'https://api-m.sandbox.paypal.com')
    
    # Email Configuration
    SMTP_SERVER: str = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT: int = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USERNAME: str = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD: str = os.getenv('SMTP_PASSWORD', '')
    
    # Test Configuration
    TESTING: bool = os.getenv('TESTING', 'false').lower() == 'true'
    E2E_TESTING: bool = os.getenv('E2E_TESTING', 'false').lower() == 'true'
    
    @classmethod
    def load_from_env(cls) -> 'Config':
        """Load configuration from environment variables"""
        config = cls()
        
        # Database
        config.DATABASE_URL = os.getenv('DATABASE_URL', config.DATABASE_URL)
        
        # Use E2E database if E2E testing is enabled
        if os.getenv('E2E_TESTING', 'false').lower() == 'true':
            config.DATABASE_URL = os.getenv('E2E_DATABASE_URL', 'sqlite:///./e_invoice_e2e_test.db')
        
        # JWT
        config.JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', config.JWT_SECRET_KEY)
        config.JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', str(config.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)))
        
        # PayPal
        config.PAYPAL_CLIENT_ID = os.getenv('PAYPAL_CLIENT_ID', config.PAYPAL_CLIENT_ID)
        config.PAYPAL_CLIENT_SECRET = os.getenv('PAYPAL_CLIENT_SECRET', config.PAYPAL_CLIENT_SECRET)
        config.PAYPAL_BASE_URL = os.getenv('PAYPAL_BASE_URL', config.PAYPAL_BASE_URL)
        
        # Email
        config.SMTP_SERVER = os.getenv('SMTP_SERVER', config.SMTP_SERVER)
        config.SMTP_PORT = int(os.getenv('SMTP_PORT', str(config.SMTP_PORT)))
        config.SMTP_USERNAME = os.getenv('SMTP_USERNAME', config.SMTP_USERNAME)
        config.SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', config.SMTP_PASSWORD)
        
        # Test flags
        config.TESTING = os.getenv('TESTING', 'false').lower() == 'true'
        config.E2E_TESTING = os.getenv('E2E_TESTING', 'false').lower() == 'true'
        
        return config


class TestConfig(Config):
    """Configuration for integration tests"""
    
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


class E2EConfig(Config):
    """Configuration for E2E tests with real database"""
    
    # E2E Database Configuration
    E2E_DATABASE_URL: str = os.getenv('E2E_DATABASE_URL', 'sqlite:///./e_invoice_e2e_test.db')
    
    # Use real logic but mock external services
    MOCK_PAYPAL_API: bool = True
    MOCK_EMAIL_SERVER: bool = True
    
    @classmethod
    def load_from_env(cls) -> 'E2EConfig':
        """Load configuration from environment variables"""
        config = cls()
        
        # E2E Database
        config.E2E_DATABASE_URL = os.getenv('E2E_DATABASE_URL', config.E2E_DATABASE_URL)
        
        # Mock settings
        config.MOCK_PAYPAL_API = os.getenv('MOCK_PAYPAL_API', 'true').lower() == 'true'
        config.MOCK_EMAIL_SERVER = os.getenv('MOCK_EMAIL_SERVER', 'true').lower() == 'true'
        
        return config
