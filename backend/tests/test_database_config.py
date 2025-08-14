#!/usr/bin/env python3
"""
Test Database Configuration
This module ensures that all tests use a separate test database instead of the production database.
"""

import os
import tempfile
import pytest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create a temporary test database file
def create_test_database():
    """Create a temporary test database file"""
    temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    temp_db.close()
    return temp_db.name

# Global test database path
TEST_DB_PATH = create_test_database()

def get_test_database_url():
    """Get test database URL"""
    return f"sqlite:///{TEST_DB_PATH}"

def get_test_engine():
    """Get test database engine"""
    return create_engine(get_test_database_url(), connect_args={"check_same_thread": False})

def get_test_session_local():
    """Get test session local"""
    return sessionmaker(bind=get_test_engine(), autoflush=False, autocommit=False)

def cleanup_test_database():
    """Clean up test database file"""
    try:
        os.unlink(TEST_DB_PATH)
    except OSError:
        pass

# Override database functions for testing
@pytest.fixture(autouse=True)
def override_database_functions():
    """Override all database functions to use test database"""
    with patch('app.database.get_database_url', get_test_database_url), \
         patch('app.database.get_engine', get_test_engine), \
         patch('app.database.get_session_local', get_test_session_local), \
         patch('app.database.get_current_session') as mock_current_session:
        
        # Mock get_current_session to return test session
        test_session = get_test_session_local()()
        mock_current_session.return_value = test_session
        
        yield
        
        # Clean up test session
        test_session.close()

# Clean up test database after all tests
@pytest.fixture(scope="session", autouse=True)
def cleanup_after_tests():
    """Clean up test database after all tests complete"""
    yield
    cleanup_test_database()
