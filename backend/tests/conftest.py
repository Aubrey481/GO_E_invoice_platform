import pytest
from unittest.mock import MagicMock, patch
from flask import Flask
import os
import sys
import tempfile

# Add the parent directory to the path so we can import app modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Ensure database isolation for all tests

# Set testing environment variables
os.environ['TESTING'] = 'true'
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'  # Use in-memory database for tests

@pytest.fixture(scope="session")
def app():
    """Create Flask app for testing"""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    # Configure test database
    app.config['DATABASE_URL'] = 'sqlite:///:memory:'
    
    return app

@pytest.fixture(scope="function")
def mock_db_session():
    """Mock database session"""
    with patch('app.database.SessionLocal') as mock:
        mock_session = MagicMock()
        mock.return_value = mock_session
        yield mock, mock_session

@pytest.fixture(scope="function")
def mock_g_context():
    """Mock Flask g context for authentication"""
    with patch('flask.g') as mock_g:
        mock_g.user_id = 1
        yield mock_g

@pytest.fixture(scope="function")
def sample_user_data():
    """Sample user data for testing"""
    return {
        "id": 1,
        "email": "test@example.com",
        "username": "testuser",
        "hashed_password": "hashed_password_123",
        "notification_email": "test@example.com"
    }

@pytest.fixture(scope="function")
def sample_invoice_data():
    """Sample invoice data for testing"""
    return {
        "invoiceNumber": "INV-001",
        "supplierGivenName": "John",
        "supplierSurname": "Doe",
        "supplierEmail": "john@example.com",
        "customerGivenName": "Jane",
        "customerSurname": "Smith",
        "customerEmail": "jane@example.com",
        "description": "Test Service",
        "quantity": 1,
        "unitPrice": "100.00",
        "gst": "10.00",
        "issueDate": "2024-01-01",
        "currency": "AUD"
    }

@pytest.fixture(scope="function")
def sample_invoice_message_data():
    """Sample invoice message data for testing"""
    return {
        "id": 1,
        "user_id": 1,
        "paypal_invoice_id": "PAY-123",
        "invoice_number": "INV-001",
        "status": "DRAFT",
        "invoice_data": {
            "invoiceNumber": "INV-001",
            "supplierGivenName": "John",
            "supplierSurname": "Doe",
            "supplierEmail": "john@example.com",
            "customerGivenName": "Jane",
            "customerSurname": "Smith",
            "customerEmail": "jane@example.com",
            "description": "Test Service",
            "quantity": 1,
            "unitPrice": "100.00",
            "gst": "10.00",
            "issueDate": "2024-01-01"
        },
        "preview_data": {
            "invoice_number": "INV-001",
            "supplier": "John Doe",
            "customer": "Jane Smith",
            "total": "110.00",
            "subtotal": "100.00",
            "gst": "10.00"
        },
        "created_at": "2024-01-01T10:00:00",
        "updated_at": "2024-01-01T10:00:00"
    }

@pytest.fixture(scope="function")
def mock_paypal_api():
    """Mock PayPal API responses"""
    with patch('app.service.invoice_service.PayPalAPI') as mock:
        mock.get_access_token.return_value = "mock_access_token"
        mock.get_invoice_details.return_value = {
            "id": "PAY-123",
            "status": "DRAFT",
            "detail": {
                "invoice_number": "INV-001",
                "metadata": {
                    "invoicer_view_url": "https://example.com/view"
                }
            }
        }
        # Ensure get_invoice_status returns a proper string, not a MagicMock
        mock.get_invoice_status.return_value = "DRAFT"
        mock.send_invoice.return_value = {
            "id": "PAY-123",
            "status": "SENT"
        }
        yield mock

@pytest.fixture(scope="function")
def mock_smtp():
    """Mock SMTP for email testing"""
    with patch('smtplib.SMTP') as mock:
        mock_instance = MagicMock()
        mock.return_value.__enter__.return_value = mock_instance
        mock.return_value.__exit__.return_value = None
        yield mock_instance

@pytest.fixture(scope="function")
def mock_requests():
    """Mock requests for HTTP calls"""
    with patch('requests.post') as mock_post, \
         patch('requests.get') as mock_get:
        
        # Mock successful POST response
        mock_post_response = MagicMock()
        mock_post_response.status_code = 201
        mock_post_response.json.return_value = {"id": "PAY-123"}
        mock_post.return_value = mock_post_response
        
        # Mock successful GET response
        mock_get_response = MagicMock()
        mock_get_response.status_code = 200
        mock_get_response.json.return_value = {
            "id": "PAY-123",
            "status": "DRAFT",
            "detail": {
                "metadata": {
                    "invoicer_view_url": "https://example.com/view"
                }
            }
        }
        mock_get.return_value = mock_get_response
        
        yield mock_post, mock_get

@pytest.fixture(scope="function")
def mock_validation_error():
    """Mock Pydantic validation error"""
    with patch('pydantic.ValidationError') as mock:
        mock.from_exception_data.return_value = MagicMock(
            errors=lambda: [
                {"loc": ["field"], "msg": "Field required"},
                {"loc": ["amount"], "msg": "Must be positive"}
            ]
        )
        yield mock

@pytest.fixture(scope="function")
def mock_logging():
    """Mock logging for testing"""
    with patch('logging.basicConfig') as mock_basic, \
         patch('logging.FileHandler') as mock_file, \
         patch('logging.StreamHandler') as mock_stream, \
         patch('logging.info') as mock_info, \
         patch('logging.error') as mock_error, \
         patch('logging.warning') as mock_warning:
        
        yield {
            'basic': mock_basic,
            'file': mock_file,
            'stream': mock_stream,
            'info': mock_info,
            'error': mock_error,
            'warning': mock_warning
        }

@pytest.fixture(scope="function")
def mock_threading():
    """Mock threading for background services"""
    with patch('threading.Thread') as mock_thread, \
         patch('threading.Lock') as mock_lock:
        
        mock_thread_instance = MagicMock()
        mock_thread.return_value = mock_thread_instance
        
        mock_lock_instance = MagicMock()
        mock_lock.return_value = mock_lock_instance
        
        yield {
            'thread': mock_thread,
            'lock': mock_lock,
            'thread_instance': mock_thread_instance,
            'lock_instance': mock_lock_instance
        }

@pytest.fixture(scope="function")
def mock_time():
    """Mock time functions for testing"""
    with patch('time.sleep') as mock_sleep, \
         patch('time.time') as mock_time_func:
        
        mock_time_func.return_value = 1640995200.0  # 2022-01-01 00:00:00
        
        yield {
            'sleep': mock_sleep,
            'time': mock_time_func
        }

@pytest.fixture(scope="function")
def mock_uuid():
    """Mock UUID generation"""
    with patch('uuid.uuid4') as mock:
        mock.return_value = "12345678-1234-5678-1234-567812345678"
        yield mock

@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine"""
    from sqlalchemy import create_engine
    from app.database import Base
    
    # Use in-memory SQLite for testing
    test_database_url = "sqlite:///:memory:"
    engine = create_engine(test_database_url, connect_args={"check_same_thread": False})
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Clean up
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_session(test_engine):
    """Create test database session"""
    from sqlalchemy.orm import sessionmaker
    
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    
    yield session
    
    # Rollback any pending transactions
    session.rollback()
    session.close()


@pytest.fixture(scope="function")
def test_user(test_session, sample_user_data):
    """Create a test user in the database"""
    from app.models.user_model import User
    
    user = User(
        email=sample_user_data["email"],
        username=sample_user_data["username"],
        hashed_password=sample_user_data["hashed_password"],
        notification_email=sample_user_data["notification_email"]
    )
    test_session.add(user)
    test_session.commit()
    test_session.refresh(user)
    
    yield user
    
    # Clean up
    test_session.delete(user)
    test_session.commit()


@pytest.fixture(scope="function")
def test_invoice_message(test_session, sample_invoice_message_data):
    """Create a test invoice message in the database"""
    from app.models.invoice_message_model import InvoiceMessage
    
    invoice = InvoiceMessage(
        user_id=sample_invoice_message_data["user_id"],
        paypal_invoice_id=sample_invoice_message_data["paypal_invoice_id"],
        invoice_number=sample_invoice_message_data["invoice_number"],
        status=sample_invoice_message_data["status"],
        invoice_data=sample_invoice_message_data["invoice_data"],
        preview_data=sample_invoice_message_data["preview_data"]
    )
    test_session.add(invoice)
    test_session.commit()
    test_session.refresh(invoice)
    
    yield invoice
    
    # Clean up
    test_session.delete(invoice)
    test_session.commit()

@pytest.fixture(scope="function")
def mock_datetime():
    """Mock datetime functions"""
    with patch('datetime.datetime') as mock:
        mock.now.return_value = MagicMock(
            strftime=lambda fmt: "2024-01-01 10:00:00",
            isoformat=lambda: "2024-01-01T10:00:00"
        )
        yield mock

@pytest.fixture(scope="function")
def mock_os_env():
    """Mock environment variables"""
    with patch.dict(os.environ, {
        'PAYPAL_CLIENT_ID': 'test_client_id',
        'PAYPAL_CLIENT_SECRET': 'test_client_secret',
        'SMTP_SERVER': 'smtp.gmail.com',
        'SMTP_PORT': '587',
        'EMAIL_USERNAME': 'test@example.com',
        'EMAIL_PASSWORD': 'test_password'
    }):
        yield

@pytest.fixture(scope="function")
def mock_base64():
    """Mock base64 encoding"""
    with patch('base64.b64encode') as mock:
        mock.return_value = b"dGVzdF9jbGllbnRfaWQ6dGVzdF9jbGllbnRfc2VjcmV0"
        yield mock

@pytest.fixture(scope="function")
def mock_reportlab():
    """Mock reportlab for PDF generation"""
    with patch('reportlab.lib.pagesizes.A4') as mock_a4, \
         patch('reportlab.platypus.SimpleDocTemplate') as mock_doc, \
         patch('reportlab.platypus.Table') as mock_table, \
         patch('reportlab.platypus.Paragraph') as mock_paragraph, \
         patch('reportlab.platypus.Spacer') as mock_spacer, \
         patch('reportlab.lib.styles.getSampleStyleSheet') as mock_styles, \
         patch('reportlab.lib.styles.ParagraphStyle') as mock_para_style, \
         patch('reportlab.lib.units.inch') as mock_inch, \
         patch('reportlab.lib.colors') as mock_colors:
        
        # Mock document template
        mock_doc_instance = MagicMock()
        mock_doc.return_value = mock_doc_instance
        
        # Mock styles
        mock_styles_instance = MagicMock()
        mock_styles.return_value = mock_styles_instance
        
        # Mock paragraph style
        mock_para_style_instance = MagicMock()
        mock_para_style.return_value = mock_para_style_instance
        
        yield {
            'a4': mock_a4,
            'doc': mock_doc,
            'table': mock_table,
            'paragraph': mock_paragraph,
            'spacer': mock_spacer,
            'styles': mock_styles,
            'para_style': mock_para_style,
            'inch': mock_inch,
            'colors': mock_colors,
            'doc_instance': mock_doc_instance,
            'styles_instance': mock_styles_instance,
            'para_style_instance': mock_para_style_instance
        }

@pytest.fixture(scope="function")
def mock_io():
    """Mock IO operations"""
    with patch('io.BytesIO') as mock_bytesio:
        mock_buffer = MagicMock()
        mock_bytesio.return_value = mock_buffer
        yield mock_bytesio, mock_buffer

@pytest.fixture(scope="function")
def mock_concurrent():
    """Mock concurrent futures"""
    with patch('concurrent.futures.ThreadPoolExecutor') as mock_executor:
        mock_context = MagicMock()
        mock_executor.return_value.__enter__.return_value = mock_context
        mock_executor.return_value.__exit__.return_value = None
        
        mock_context.map.return_value = [
            (MagicMock(), "draft"),
            (MagicMock(), "sent")
        ]
        
        yield mock_executor, mock_context

# Override database functions to use test database
@pytest.fixture(autouse=True)
def override_database():
    """Override database functions to use test database for all tests"""
    # Create a temporary test database file instead of in-memory
    import tempfile
    import os
    
    # Create a temporary database file
    temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    temp_db.close()
    temp_db_path = temp_db.name
    
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from app.database import Base
        
        # Create test database with tables
        test_database_url = f"sqlite:///{temp_db_path}"
        test_engine = create_engine(test_database_url, connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=test_engine)
        
        # Create test session factory
        test_session_local = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
        
        # More comprehensive patching - patch at multiple levels
        patches = [
            patch('app.database.get_database_url', return_value=test_database_url),
            patch('app.database.get_engine', return_value=test_engine),
            patch('app.database.get_session_local', return_value=test_session_local),
            patch('app.database.SessionLocal', return_value=test_session_local()),
            # Patch SessionLocal imports in test files
            patch('tests.test_integration_database.SessionLocal', return_value=test_session_local()),
        ]
        
        # Apply all patches
        for p in patches:
            p.start()
        
        try:
            yield
        finally:
            # Stop all patches
            for p in patches:
                p.stop()
            
            # Clean up
            Base.metadata.drop_all(bind=test_engine)
            test_engine.dispose()
    
    finally:
        # Always clean up the temporary database file
        try:
            os.unlink(temp_db_path)
        except OSError:
            pass
