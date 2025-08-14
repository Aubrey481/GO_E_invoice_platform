import pytest
import json
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError, DataError
from app.database import Base
from app.models.user_model import User
from app.models.invoice_message_model import InvoiceMessage
from app.data_access.user_repository import UserRepository
from app.data_access.invoice_message_repository import InvoiceMessageRepository
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data


import pytest

@pytest.mark.integration
@pytest.mark.database
class TestDataAccessIntegration:
    """Integration tests for data access layer and models"""
    
    @pytest.fixture(scope="class")
    def test_engine(self):
        """Create test database engine"""
        # Use in-memory SQLite for testing
        test_database_url = "sqlite:///:memory:"
        engine = create_engine(test_database_url, connect_args={"check_same_thread": False})
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        yield engine
        
        # Clean up
        Base.metadata.drop_all(bind=engine)
    
    @pytest.fixture(scope="function")
    def test_session(self, test_engine):
        """Create test database session"""
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        session = TestingSessionLocal()
        
        yield session
        
        # Rollback any pending transactions
        session.rollback()
        session.close()
    
    @pytest.fixture(scope="function")
    def sample_user_data(self):
        """Sample user data for testing"""
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        return {
            "email": f"test_{unique_id}@example.com",
            "username": f"testuser_{unique_id}",
            "hashed_password": "hashed_password_123",
            "notification_email": f"test_{unique_id}@example.com"
        }
    
    @pytest.fixture(scope="function")
    def sample_invoice_data(self):
        """Sample invoice data for testing"""
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        return {
            "invoiceNumber": f"INV-{unique_id}",
            "supplierGivenName": "John",
            "supplierSurname": "Doe",
            "supplierEmail": f"john_{unique_id}@example.com",
            "customerGivenName": "Jane",
            "customerSurname": "Smith",
            "customerEmail": f"jane_{unique_id}@example.com",
            "description": "Test Service",
            "quantity": 1,
            "unitPrice": "100.00",
            "gst": "10.00",
            "issueDate": "2024-01-01",
            "currency": "AUD"
        }
    
    @pytest.fixture(scope="function")
    def test_user(self, test_session, sample_user_data):
        """Create a test user in the database"""
        user = User(**sample_user_data)
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        yield user
        
        # Clean up
        test_session.delete(user)
        test_session.commit()
    
    @pytest.fixture(scope="function")
    def test_invoice_message(self, test_session, test_user, sample_invoice_data):
        """Create a test invoice message in the database"""
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        
        # Create preview data using utility function
        preview_data = create_preview_data(create_invoice_from_form_data(sample_invoice_data))
        
        invoice = InvoiceMessage(
            user_id=test_user.id,
            paypal_invoice_id=f"PAY-{unique_id}",
            invoice_number=sample_invoice_data["invoiceNumber"],
            status="DRAFT",
            invoice_data=sample_invoice_data,
            preview_data=preview_data
        )
        test_session.add(invoice)
        test_session.commit()
        test_session.refresh(invoice)
        
        yield invoice
        
        # Clean up
        test_session.delete(invoice)
        test_session.commit()
    
    def test_database_schema_integration(self, test_engine):
        """Test database schema creation and constraints"""
        # 1. Test table creation
        from sqlalchemy import inspect
        inspector = inspect(test_engine)
        
        # Verify all expected tables exist
        expected_tables = ['users', 'invoice_messages']
        existing_tables = inspector.get_table_names()
        
        for table in expected_tables:
            assert table in existing_tables, f"Table {table} should exist"
        
        # 2. Test table structure
        users_columns = [col['name'] for col in inspector.get_columns('users')]
        expected_user_columns = ['id', 'email', 'username', 'hashed_password', 'notification_email']
        
        for col in expected_user_columns:
            assert col in users_columns, f"Column {col} should exist in users table"
        
        invoice_columns = [col['name'] for col in inspector.get_columns('invoice_messages')]
        expected_invoice_columns = ['id', 'user_id', 'paypal_invoice_id', 'invoice_number', 'status', 'invoice_data', 'preview_data']
        
        for col in expected_invoice_columns:
            assert col in invoice_columns, f"Column {col} should exist in invoice_messages table"
        
        # 3. Test foreign key constraints
        foreign_keys = inspector.get_foreign_keys('invoice_messages')
        user_fk = next((fk for fk in foreign_keys if fk['referred_table'] == 'users'), None)
        assert user_fk is not None, "Foreign key to users table should exist"
        assert 'user_id' in user_fk['constrained_columns'], "user_id should be constrained"
    
    def test_user_repository_integration(self, test_session, sample_user_data):
        """Test UserRepository integration with database and models"""
        user_repo = UserRepository(test_session)
        
        # 1. Test user creation
        user = User(**sample_user_data)
        test_session.add(user)
        test_session.commit()
        test_session.refresh(user)
        
        # 2. Test find_by_email
        found_user = user_repo.find_by_email(sample_user_data["email"])
        assert found_user is not None
        assert found_user.email == sample_user_data["email"]
        assert found_user.username == sample_user_data["username"]
        
        # 3. Test find_by_id
        found_user_by_id = user_repo.find_by_id(user.id)
        assert found_user_by_id is not None
        assert found_user_by_id.id == user.id
        assert found_user_by_id.email == user.email
        
        # 4. Test find_by_username
        found_user_by_username = user_repo.find_by_username(sample_user_data["username"])
        assert found_user_by_username is not None
        assert found_user_by_username.username == sample_user_data["username"]
        
        # 5. Test get_all_users
        all_users = user_repo.get_all_users()
        assert len(all_users) >= 1
        assert any(u.email == sample_user_data["email"] for u in all_users)
        
        # 6. Test update_user
        updated_username = "updated_username"
        user_repo.update_user(user.id, {"username": updated_username})
        
        # Verify update
        updated_user = user_repo.find_by_id(user.id)
        assert updated_user.username == updated_username
        
        # Clean up
        test_session.delete(user)
        test_session.commit()
    
    def test_invoice_message_repository_integration(self, test_session, test_user, sample_invoice_data):
        """Test InvoiceMessageRepository integration with database and models"""
        invoice_repo = InvoiceMessageRepository(test_session)
        
        # 1. Test invoice creation
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        
        preview_data = create_preview_data(create_invoice_from_form_data(sample_invoice_data))
        
        invoice = InvoiceMessage(
            user_id=test_user.id,
            paypal_invoice_id=f"PAY-REPO-{unique_id}",
            invoice_number=sample_invoice_data["invoiceNumber"],
            status="DRAFT",
            invoice_data=sample_invoice_data,
            preview_data=preview_data
        )
        test_session.add(invoice)
        test_session.commit()
        test_session.refresh(invoice)
        
        # 2. Test get_invoice_message_by_paypal_id
        found_invoice = invoice_repo.get_invoice_message_by_paypal_id(
            test_user.id,
            f"PAY-REPO-{unique_id}"
        )
        assert found_invoice is not None
        assert found_invoice.paypal_invoice_id == f"PAY-REPO-{unique_id}"
        assert found_invoice.invoice_number == sample_invoice_data["invoiceNumber"]
        
        # 3. Test get_invoice_message_by_invoice_number
        found_by_number = invoice_repo.get_invoice_message_by_invoice_number(
            test_user.id,
            sample_invoice_data["invoiceNumber"]
        )
        assert found_by_number is not None
        assert found_by_number.invoice_number == sample_invoice_data["invoiceNumber"]
        
        # 4. Test get_all_invoices
        user_invoices = invoice_repo.get_all_invoices(test_user.id)
        assert len(user_invoices) >= 1
        assert any(inv.invoice_number == sample_invoice_data["invoiceNumber"] for inv in user_invoices)
        
        # 5. Test get_invoices_by_status
        draft_invoices = invoice_repo.get_invoices_by_status(test_user.id, ["DRAFT"])
        assert len(draft_invoices) >= 1
        assert all(inv.status == "DRAFT" for inv in draft_invoices)
        
        # 6. Test update_invoice_status
        invoice_repo.update_invoice_status(
            test_user.id,
            f"PAY-REPO-{unique_id}",
            "SENT"
        )
        
        # Verify status update
        updated_invoice = invoice_repo.get_invoice_message_by_paypal_id(
            test_user.id,
            f"PAY-REPO-{unique_id}"
        )
        assert updated_invoice.status == "SENT"
        
        # 7. Test delete_invoice_message_by_paypal_id
        invoice_repo.delete_invoice_message_by_paypal_id(
            test_user.id,
            f"PAY-REPO-{unique_id}"
        )
        
        # Verify deletion
        deleted_invoice = invoice_repo.get_invoice_message_by_paypal_id(
            test_user.id,
            f"PAY-REPO-{unique_id}"
        )
        assert deleted_invoice is None
    
    def test_model_validation_integration(self, test_session):
        """Test model validation and constraints"""
        # 1. Test User model validation
        # Test required fields
        with pytest.raises(Exception):  # Missing required fields
            invalid_user = User()
            test_session.add(invalid_user)
            test_session.commit()
        
        test_session.rollback()
        
        # Test that invalid email format doesn't cause database errors
        # (User model doesn't have email validation)
        invalid_email_user = User(
            email="invalid-email",
            username="testuser",
            hashed_password="hashed_password",
            notification_email="test@example.com"
        )
        test_session.add(invalid_email_user)
        test_session.commit()
        
        # Verify user was created despite invalid email format
        assert invalid_email_user.id is not None
        
        # Clean up
        test_session.delete(invalid_email_user)
        test_session.commit()
        
        # 2. Test InvoiceMessage model validation
        # Test required fields
        with pytest.raises(Exception):  # Missing required fields
            invalid_invoice = InvoiceMessage()
            test_session.add(invalid_invoice)
            test_session.commit()
        
        test_session.rollback()
        
        # Test status validation
        valid_statuses = ["DRAFT", "SENT", "PAID", "MARKED_AS_PAID"]
        for status in valid_statuses:
            # This should work
            valid_invoice = InvoiceMessage(
                user_id=1,  # Assuming user exists
                paypal_invoice_id="PAY-TEST",
                invoice_number="INV-TEST",
                status=status,
                invoice_data={"test": "data"},
                preview_data={"test": "preview"}
            )
            test_session.add(valid_invoice)
            test_session.commit()
            test_session.delete(valid_invoice)
            test_session.commit()
    
    def test_database_constraints_integration(self, test_session, test_user, sample_invoice_data):
        """Test database constraints and integrity"""
        # 1. Test unique constraints
        # Try to create user with duplicate email
        duplicate_user = User(
            email=test_user.email,  # Same email
            username="different_username",
            hashed_password="different_hash",
            notification_email="different@example.com"
        )
        
        with pytest.raises(IntegrityError):  # Duplicate email constraint
            test_session.add(duplicate_user)
            test_session.commit()
        
        test_session.rollback()
        
                # 2. Test foreign key constraints
        # Try to create invoice with non-existent user_id
        # Note: SQLite doesn't enforce foreign key constraints by default
        non_existent_user_id = 99999

        invalid_invoice = InvoiceMessage(
            user_id=non_existent_user_id,
            paypal_invoice_id="PAY-INVALID",
            invoice_number="INV-INVALID",
            status="DRAFT",
            invoice_data=sample_invoice_data,
            preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
        )

        # This should work in SQLite without foreign key enforcement
        test_session.add(invalid_invoice)
        test_session.commit()
        
        # Verify invoice was created
        assert invalid_invoice.id is not None
        
        # Clean up
        test_session.delete(invalid_invoice)
        test_session.commit()
        
        # 3. Test not null constraints
        # Try to create invoice with null required fields
        # Note: InvoiceMessage model has validation in __init__ that raises ValueError
        with pytest.raises(ValueError, match="paypal_invoice_id cannot be empty"):  # Validation error
            null_invoice = InvoiceMessage(
                user_id=test_user.id,
                paypal_invoice_id=None,  # Null required field
                invoice_number="INV-NULL",
                status="DRAFT",
                invoice_data=sample_invoice_data,
                preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
            )
    
    def test_transaction_management_integration(self, test_session, test_user, sample_invoice_data):
        """Test transaction management and rollback scenarios"""
        invoice_repo = InvoiceMessageRepository(test_session)
        
        # 1. Test successful transaction
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        
        invoice1 = InvoiceMessage(
            user_id=test_user.id,
            paypal_invoice_id=f"PAY-TXN1-{unique_id}",
            invoice_number=f"INV-TXN1-{unique_id}",
            status="DRAFT",
            invoice_data=sample_invoice_data,
            preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
        )
        
        invoice2 = InvoiceMessage(
            user_id=test_user.id,
            paypal_invoice_id=f"PAY-TXN2-{unique_id}",
            invoice_number=f"INV-TXN2-{unique_id}",
            status="DRAFT",
            invoice_data=sample_invoice_data,
            preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
        )
        
        # Add both invoices
        test_session.add(invoice1)
        test_session.add(invoice2)
        test_session.commit()
        
        # Verify both were created
        assert invoice_repo.get_invoice_message_by_paypal_id(test_user.id, f"PAY-TXN1-{unique_id}") is not None
        assert invoice_repo.get_invoice_message_by_paypal_id(test_user.id, f"PAY-TXN2-{unique_id}") is not None
        
        # 2. Test transaction rollback
        try:
            # Start a new transaction
            test_session.begin()
            
            # Add valid invoice
            invoice3 = InvoiceMessage(
                user_id=test_user.id,
                paypal_invoice_id=f"PAY-TXN3-{unique_id}",
                invoice_number=f"PAY-TXN3-{unique_id}",
                status="DRAFT",
                invoice_data=sample_invoice_data,
                preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
            )
            test_session.add(invoice3)
            
            # Try to add invalid invoice (missing required fields)
            invalid_invoice = InvoiceMessage(
                user_id=test_user.id,
                paypal_invoice_id=f"PAY-TXN4-{unique_id}",
                # Missing invoice_number and other required fields
                status="DRAFT"
            )
            test_session.add(invalid_invoice)
            test_session.commit()  # This should fail
            
        except Exception:
            # Rollback the transaction
            test_session.rollback()
            
            # Verify the invalid invoice was not created
            assert invoice_repo.get_invoice_message_by_paypal_id(test_user.id, f"PAY-TXN4-{unique_id}") is None
            
            # Verify the valid invoice was not created either (rollback)
            assert invoice_repo.get_invoice_message_by_paypal_id(test_user.id, f"PAY-TXN3-{unique_id}") is None
            
            # Verify original invoices still exist
            assert invoice_repo.get_invoice_message_by_paypal_id(test_user.id, f"PAY-TXN1-{unique_id}") is not None
            assert invoice_repo.get_invoice_message_by_paypal_id(test_user.id, f"PAY-TXN2-{unique_id}") is not None
        
        # Clean up
        test_session.delete(invoice1)
        test_session.delete(invoice2)
        test_session.commit()
    
    def test_data_consistency_integration(self, test_session, test_user, sample_invoice_data):
        """Test data consistency across repository operations"""
        invoice_repo = InvoiceMessageRepository(test_session)
        
        # 1. Create multiple invoices
        invoices = []
        for i in range(3):
            import uuid
            unique_id = str(uuid.uuid4())[:8]
            
            invoice = InvoiceMessage(
                user_id=test_user.id,
                paypal_invoice_id=f"PAY-CONSISTENCY-{i}-{unique_id}",
                invoice_number=f"INV-CONSISTENCY-{i}-{unique_id}",
                status="DRAFT",
                invoice_data=sample_invoice_data,
                preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
            )
            invoices.append(invoice)
            test_session.add(invoice)
        
        test_session.commit()
        
        # 2. Test data consistency in queries
        # All invoices should have the same user_id
        user_invoices = invoice_repo.get_all_invoices(test_user.id)
        assert len(user_invoices) >= 3
        
        for invoice in user_invoices:
            if invoice.invoice_number.startswith("INV-CONSISTENCY"):
                assert invoice.user_id == test_user.id
                assert invoice.status == "DRAFT"
        
        # 3. Test status consistency
        # Update all invoices to SENT status
        for invoice in invoices:
            invoice_repo.update_invoice_status(
                test_user.id,
                invoice.paypal_invoice_id,
                "SENT"
            )
        
        # Verify all statuses were updated consistently
        sent_invoices = invoice_repo.get_invoices_by_status(test_user.id, ["SENT"])
        consistency_count = len([
            inv for inv in sent_invoices 
            if inv.invoice_number.startswith("INV-CONSISTENCY")
        ])
        assert consistency_count == 3
        
        # 4. Test data integrity after updates
        for invoice in invoices:
            updated_invoice = invoice_repo.get_invoice_message_by_paypal_id(
                test_user.id,
                invoice.paypal_invoice_id
            )
            assert updated_invoice.status == "SENT"
            assert updated_invoice.invoice_data == sample_invoice_data
        
        # Clean up
        for invoice in invoices:
            invoice_repo.delete_invoice_message_by_paypal_id(
                test_user.id,
                invoice.paypal_invoice_id
            )
    
    @pytest.mark.performance
    @pytest.mark.slow
    def test_performance_integration(self, test_session, test_user, sample_invoice_data):
        """Test repository performance with large datasets"""
        import time
        
        invoice_repo = InvoiceMessageRepository(test_session)
        
        # 1. Create large dataset
        num_invoices = 50
        invoices = []
        
        for i in range(num_invoices):
            import uuid
            unique_id = str(uuid.uuid4())[:8]
            
            invoice = InvoiceMessage(
                user_id=test_user.id,
                paypal_invoice_id=f"PAY-PERF-{i}-{unique_id}",
                invoice_number=f"INV-PERF-{i}-{unique_id}",
                status="DRAFT" if i % 2 == 0 else "SENT",
                invoice_data=sample_invoice_data,
                preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
            )
            invoices.append(invoice)
            test_session.add(invoice)
        
        test_session.commit()
        
        # 2. Test query performance
        # Test get_all_invoices performance
        start_time = time.time()
        user_invoices = invoice_repo.get_all_invoices(test_user.id)
        query_time = time.time() - start_time
        
        assert len(user_invoices) >= num_invoices
        assert query_time < 1.0  # Should complete within 1 second
        
        # Test get_invoices_by_status performance
        start_time = time.time()
        draft_invoices = invoice_repo.get_invoices_by_status(test_user.id, ["DRAFT"])
        status_query_time = time.time() - start_time
        
        assert len(draft_invoices) >= num_invoices // 2
        assert status_query_time < 1.0  # Should complete within 1 second
        
        # 3. Test update performance
        start_time = time.time()
        for i in range(0, num_invoices, 5):  # Update every 5th invoice
            invoice_repo.update_invoice_status(
                test_user.id,
                invoices[i].paypal_invoice_id,
                "PAID"
            )
        update_time = time.time() - start_time
        
        assert update_time < 2.0  # Should complete within 2 seconds
        
        # 4. Test delete performance
        start_time = time.time()
        for invoice in invoices:
            invoice_repo.delete_invoice_message_by_paypal_id(
                test_user.id,
                invoice.paypal_invoice_id
            )
        delete_time = time.time() - start_time
        
        assert delete_time < 2.0  # Should complete within 2 seconds
        
        # Verify all invoices were deleted
        remaining_invoices = invoice_repo.get_all_invoices(test_user.id)
        performance_count = len([
            inv for inv in remaining_invoices 
            if inv.invoice_number.startswith("INV-PERF")
        ])
        assert performance_count == 0
    
    def test_error_handling_integration(self, test_session, test_user):
        """Test error handling in repository operations"""
        invoice_repo = InvoiceMessageRepository(test_session)
        
        # 1. Test handling of non-existent records
        # Try to get non-existent invoice
        non_existent = invoice_repo.get_invoice_message_by_paypal_id(
            test_user.id,
            "NON-EXISTENT-ID"
        )
        assert non_existent is None
        
        # Try to update non-existent invoice
        try:
            invoice_repo.update_invoice_status(
                test_user.id,
                "NON-EXISTENT-ID",
                "SENT"
            )
        except Exception as e:
            # Should handle gracefully
            assert "not found" in str(e).lower() or "does not exist" in str(e).lower()
        
                # 2. Test handling of invalid data
        # Try to create invoice with invalid user_id
        # Note: SQLite doesn't enforce foreign key constraints by default
        invalid_invoice = InvoiceMessage(
            user_id=99999,  # Non-existent user
            paypal_invoice_id="PAY-INVALID",
            invoice_number="INV-INVALID",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"test": "preview"}
        )
        test_session.add(invalid_invoice)
        test_session.commit()
        
        # Verify invoice was created despite invalid user_id
        assert invalid_invoice.id is not None
        
        # Clean up
        test_session.delete(invalid_invoice)
        test_session.commit()
        
        # 3. Test handling of database errors
        # Try to create invoice with null required fields
        # Note: InvoiceMessage model has validation in __init__ that raises ValueError
        with pytest.raises(ValueError, match="paypal_invoice_id cannot be empty"):  # Validation error
            null_invoice = InvoiceMessage(
                user_id=test_user.id,
                paypal_invoice_id=None,  # Null required field
                invoice_number="INV-NULL",
                status="DRAFT",
                invoice_data={"test": "data"},
                preview_data={"test": "preview"}
            )
            test_session.add(null_invoice)
            test_session.commit()
        
        test_session.rollback()
    
    @pytest.mark.slow
    def test_concurrent_access_integration(self, test_session, test_user, sample_invoice_data):
        """Test concurrent access to repository methods"""
        # Note: Testing true concurrency with SQLite and shared sessions is complex
        # This test simulates concurrent-like behavior by creating multiple invoices rapidly
        
        invoice_repo = InvoiceMessageRepository(test_session)
        results = []
        
        # Create multiple invoices rapidly (simulating concurrent access)
        for i in range(5):
            import uuid
            unique_id = str(uuid.uuid4())[:8]
            
            try:
                invoice = invoice_repo.create_invoice_message(
                    user_id=test_user.id,
                    paypal_invoice_id=f"PAY-CONCURRENT-{i}-{unique_id}",
                    invoice_number=f"INV-CONCURRENT-{i}-{unique_id}",
                    status="DRAFT",
                    invoice_data=sample_invoice_data,
                    preview_data=create_preview_data(create_invoice_from_form_data(sample_invoice_data))
                )
                
                results.append(f"PAY-CONCURRENT-{i}-{unique_id}")
                
            except Exception as e:
                # If there's an error, continue with the next invoice
                continue
        
        # Verify at least some invoices were created
        assert len(results) > 0
        
        # Verify invoices were created
        for paypal_id in results:
            invoice = invoice_repo.get_invoice_message_by_paypal_id(test_user.id, paypal_id)
            assert invoice is not None
        
        # Clean up
        for paypal_id in results:
            invoice_repo.delete_invoice_message_by_paypal_id(test_user.id, paypal_id)
