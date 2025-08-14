"""
E-Invoice Backend Application Factory

This module provides the Flask application factory pattern for creating
and configuring the E-Invoice application.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from app.controller.auth_controller import auth_bp
from app.controller.invoice_controller import invoice_bp
from app.database import Base, engine
from app.exceptions import AppError
from app.service.auto_refresh_service import auto_refresh_service

# Import models to ensure they are registered with SQLAlchemy
from app.models.user_model import User
from app.models.invoice_message_model import InvoiceMessage


def create_app(config=None, custom_engine=None):
    """
    Application factory function
    
    Args:
        config: Optional configuration object or dictionary
        custom_engine: Optional custom database engine to use instead of the default
        
    Returns:
        Flask application instance
    """
    # Load environment variables
    load_dotenv()
    
    # Load configuration
    if config is None:
        from app.config import Config
        config = Config.load_from_env()
    
    # Create Flask app
    app = Flask(__name__)
    app.secret_key = 'super-secret-key-2024'
    
    # Apply configuration
    app.config.from_object(config)
    
    # Configure CORS
    CORS(app, supports_credentials=True, origins=["http://localhost:5173", "http://127.0.0.1:5173"])
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(invoice_bp, url_prefix='/invoice')
    
    # Create database tables if not in testing mode OR if custom engine is provided
    if not app.config.get('TESTING', False) or custom_engine is not None:
        with app.app_context():
            # Use custom engine if provided, otherwise use default
            db_engine = custom_engine or engine
            Base.metadata.create_all(bind=db_engine)
    
    # Error handler
    @app.errorhandler(AppError)
    def handle_app_error(e):
        response = {
            "error": {
                "type": e.error_type,
                "message": e.message
            }
        }
        return jsonify(response), e.status_code
    
    # Start auto-refresh service if not in testing mode
    if not app.config.get('TESTING', False):
        try:
            auto_refresh_service.start_auto_refresh()
        except Exception as e:
            print(f"Warning: Could not start auto-refresh service: {e}")
    
    return app


def create_test_app(config=None):
    """
    Create Flask app for testing purposes
    
    Args:
        config: Optional configuration object or dictionary
        
    Returns:
        Flask application instance configured for testing
    """
    app = create_app(config)
    app.config['TESTING'] = True
    
    # Disable auto-refresh service for testing
    try:
        auto_refresh_service.stop_auto_refresh()
    except:
        pass
    
    return app
