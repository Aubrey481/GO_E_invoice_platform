"""
E2E Test Database Setup

This module provides utilities for setting up and managing the E2E test database.
Environment variables are set only when explicitly running E2E tests to prevent
contamination of the production database.
"""

import os
import sqlite3
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Only set E2E environment variables when explicitly running E2E tests
# This prevents accidental contamination of the production database
def _set_e2e_environment():
    """Set E2E testing environment variables"""
    os.environ['E2E_TESTING'] = 'true'
    os.environ['E2E_DATABASE_URL'] = 'sqlite:///:memory:'
    os.environ['TESTING'] = 'true'
    
    # Mock external services for E2E tests
    os.environ['MOCK_PAYPAL_API'] = 'true'
    os.environ['MOCK_EMAIL_SERVER'] = 'true'

# Don't set environment variables at import time
# They will be set when setup_e2e_environment() is called

class E2EDatabaseManager:
    """Manages E2E test database connections"""
    
    def __init__(self, database_url=None):
        self.database_url = database_url or os.getenv('E2E_DATABASE_URL', 'sqlite:///:memory:')
        self.engine = None
        self.SessionLocal = None
        self._setup_database()
    
    def _setup_database(self):
        """Set up the E2E test database"""
        print(f"🔧 Setting up E2E test database: {self.database_url}")
        
        # Create engine with appropriate settings for testing
        if ':memory:' in self.database_url:
            # In-memory database for better isolation
            self.engine = create_engine(
                self.database_url,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool,
                pool_pre_ping=True
            )
        else:
            # File-based database
            self.engine = create_engine(
                self.database_url,
                connect_args={"check_same_thread": False},
                pool_pre_ping=True
            )
        
        # Create session factory
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False
        )
        
        print("✅ E2E test database setup complete")
    
    def get_session(self):
        """Get a new database session"""
        return self.SessionLocal()
    
    def cleanup(self):
        """Clean up database resources"""
        if self.engine:
            self.engine.dispose()
        print("🧹 Cleaning up E2E test database...")
        print("✅ E2E test database cleanup complete")

def setup_e2e_environment():
    """Set up E2E testing environment variables"""
    _set_e2e_environment()
    print("🌍 E2E testing environment configured")

def create_e2e_database():
    """Create and return an E2E database manager"""
    return E2EDatabaseManager()


if __name__ == "__main__":
    # Test the database setup
    setup_e2e_environment()
    
    db_manager = create_e2e_database()
    db_manager.cleanup() # Use the new cleanup method
    
    # Test session creation
    session = db_manager.get_session()
    print("✅ Session creation successful")
    session.close()
    
    # Cleanup
    db_manager.cleanup() # Use the new cleanup method
    print("🎯 E2E database setup test completed successfully!")
