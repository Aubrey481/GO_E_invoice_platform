# app/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from flask import g, current_app

# database setup
def get_database_url():
    """Get database URL from environment or config"""
    # Check if E2E testing is enabled
    e2e_testing = os.getenv('E2E_TESTING', 'false').lower() == 'true'
    
    if e2e_testing:
        url = os.getenv('E2E_DATABASE_URL', 'sqlite:///./e_invoice_e2e_test.db')
        return url
    
    # Safety check: Warn if we're in a test environment but not using test database
    if os.getenv('TESTING', 'false').lower() == 'true' and not e2e_testing:
        print("⚠️  WARNING: Tests are running but E2E_TESTING is not set!")
        print("⚠️  This could cause tests to write to the production database!")
        print("⚠️  Set E2E_TESTING=true for E2E tests or use test database for unit tests")
    
    # Default database URL
    url = os.getenv('DATABASE_URL', 'sqlite:///./data/e_invoice.db')
    return url

def get_engine():
    """Get database engine - lazy creation"""
    # Check if we're in a Flask app context and have a custom engine
    try:
        from flask import current_app
        if current_app and current_app.config.get('DATABASE_ENGINE'):
            return current_app.config['DATABASE_ENGINE']
    except RuntimeError:
        pass
    
    url = get_database_url()
    return create_engine(url, connect_args={"check_same_thread": False})

def get_session_local():
    """Get session local - lazy creation"""
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False)

# Lazy database setup
_engine = None
_SessionLocal = None

def get_lazy_engine():
    """Get or create database engine"""
    global _engine
    if _engine is None:
        _engine = get_engine()
    return _engine

def get_lazy_session_local():
    """Get or create session local"""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = get_session_local()
    return _SessionLocal

def get_current_session():
    """Get current database session, checking for custom session in app context"""
    try:
        # Check if we're in a Flask app context and have a custom session
        if current_app and current_app.config.get('E2E_DB_MANAGER'):
            # Use the e2e database session
            return current_app.config['E2E_DB_MANAGER'].get_session()
        else:
            # Use the default session
            return get_lazy_session_local()()
    except RuntimeError:
        # Not in Flask app context, use default session
        return get_lazy_session_local()()

# For backward compatibility
engine = get_lazy_engine()
SessionLocal = get_lazy_session_local()
Base = declarative_base()
