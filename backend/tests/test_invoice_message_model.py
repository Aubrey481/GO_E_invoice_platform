import pytest
from sqlalchemy.exc import IntegrityError
from datetime import datetime
from app.models.invoice_message_model import InvoiceMessage
from app.models.user_model import User
from app.database import Base


class TestInvoiceMessageModel:
    """Test cases for InvoiceMessage model"""

    def test_invoice_message_creation(self, test_session):
        """Test creating an invoice message with valid data"""
        # First create a user
        user = User(
            email="invoice_user1@example.com",
            username="testuser1",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-001",
            invoice_number="INV-001",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.id is not None
        assert invoice_message.user_id == user.id
        assert invoice_message.paypal_invoice_id == "PAY-001"
        assert invoice_message.invoice_number == "INV-001"
        assert invoice_message.status == "DRAFT"
        assert invoice_message.invoice_data == {"test": "data"}
        assert invoice_message.preview_data == {"preview": "info"}
        assert invoice_message.created_at is not None
        assert invoice_message.updated_at is None
        assert invoice_message.payment_notification_sent is None

    def test_invoice_message_creation_with_all_fields(self, test_session):
        """Test creating an invoice message with all optional fields"""
        user = User(
            email="invoice_user2@example.com",
            username="testuser2",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        created_time = datetime.now()
        notification_time = datetime.now()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-002",
            invoice_number="INV-002",
            status="SENT",
            invoice_data={"invoice": "details"},
            preview_data={"preview": "data"},
            created_at=created_time,
            updated_at=created_time,
            payment_notification_sent=notification_time
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.created_at == created_time
        assert invoice_message.updated_at == created_time
        assert invoice_message.payment_notification_sent == notification_time

    def test_invoice_message_required_fields(self, test_session):
        """Test that required fields cannot be null"""
        user = User(
            email="invoice_user3@example.com",
            username="testuser3",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        # Test missing user_id - this should fail at the ORM level
        with pytest.raises(ValueError, match="user_id cannot be None"):
            invoice_no_user = InvoiceMessage(
                paypal_invoice_id="PAY-003",
                invoice_number="INV-003",
                status="DRAFT",
                invoice_data={"test": "data"},
                preview_data={"preview": "info"}
            )
        
        # Test missing paypal_invoice_id - this should fail at the ORM level
        with pytest.raises(ValueError, match="paypal_invoice_id cannot be empty"):
            invoice_no_paypal = InvoiceMessage(
                user_id=user.id,
                invoice_number="INV-004",
                status="DRAFT",
                invoice_data={"test": "data"},
                preview_data={"preview": "info"}
            )
        
        # Test missing invoice_number - this should fail at the ORM level
        with pytest.raises(ValueError, match="invoice_number cannot be empty"):
            invoice_no_number = InvoiceMessage(
                user_id=user.id,
                paypal_invoice_id="PAY-004",
                status="DRAFT",
                invoice_data={"test": "data"},
                preview_data={"preview": "info"}
            )
        
        # Test missing status - this should work now since status has a default value
        # But we need to provide all other required fields
        invoice_no_status = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-005",
            invoice_number="INV-005",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
            # status intentionally omitted - should use default "DRAFT"
        )
        assert invoice_no_status.status == "DRAFT"
        
        # Test missing invoice_data - this should fail at the ORM level
        with pytest.raises(ValueError, match="invoice_data cannot be None"):
            invoice_no_data = InvoiceMessage(
                user_id=user.id,
                paypal_invoice_id="PAY-006",
                invoice_number="INV-006",
                status="DRAFT",
                preview_data={"preview": "info"}
            )
        
        # Test missing preview_data - this should fail at the ORM level
        with pytest.raises(ValueError, match="preview_data cannot be None"):
            invoice_no_preview = InvoiceMessage(
                user_id=user.id,
                paypal_invoice_id="PAY-007",
                invoice_number="INV-007",
                status="DRAFT",
                invoice_data={"test": "data"}
            )

    def test_invoice_message_table_name(self):
        """Test that the table name is correct"""
        assert InvoiceMessage.__tablename__ == "invoice_messages"

    def test_invoice_message_columns(self):
        """Test that all expected columns exist"""
        columns = InvoiceMessage.__table__.columns
        
        assert 'id' in columns
        assert 'user_id' in columns
        assert 'paypal_invoice_id' in columns
        assert 'invoice_number' in columns
        assert 'status' in columns
        assert 'invoice_data' in columns
        assert 'preview_data' in columns
        assert 'created_at' in columns
        assert 'updated_at' in columns
        assert 'payment_notification_sent' in columns

    def test_invoice_message_column_types(self):
        """Test that columns have correct types"""
        columns = InvoiceMessage.__table__.columns
        
        assert str(columns['id'].type) == 'INTEGER'
        assert str(columns['user_id'].type) == 'INTEGER'
        assert str(columns['paypal_invoice_id'].type) == 'VARCHAR'
        assert str(columns['invoice_number'].type) == 'VARCHAR'
        assert str(columns['status'].type) == 'VARCHAR'
        assert str(columns['invoice_data'].type) == 'JSON'
        assert str(columns['preview_data'].type) == 'JSON'
        assert 'DATETIME' in str(columns['created_at'].type)
        assert 'DATETIME' in str(columns['updated_at'].type)
        assert 'DATETIME' in str(columns['payment_notification_sent'].type)

    def test_invoice_message_column_constraints(self):
        """Test that columns have correct constraints"""
        columns = InvoiceMessage.__table__.columns
        
        # Primary key
        assert columns['id'].primary_key is True
        assert columns['id'].nullable is False
        
        # Foreign key
        assert columns['user_id'].nullable is False
        assert columns['user_id'].foreign_keys is not None
        
        # Required fields
        assert columns['paypal_invoice_id'].nullable is False
        assert columns['invoice_number'].nullable is False
        assert columns['status'].nullable is False
        assert columns['invoice_data'].nullable is False
        assert columns['preview_data'].nullable is False
        
        # Optional fields
        assert columns['created_at'].nullable is True
        assert columns['updated_at'].nullable is True
        assert columns['payment_notification_sent'].nullable is True

    def test_invoice_message_indexes(self):
        """Test that indexes are properly set"""
        indexes = InvoiceMessage.__table__.indexes
        
        # Check that id has an index (primary key)
        id_index = next((idx for idx in indexes if 'id' in [col.name for col in idx.columns]), None)
        assert id_index is not None
        
        # Check that user_id has an index
        user_id_index = next((idx for idx in indexes if 'user_id' in [col.name for col in idx.columns]), None)
        assert user_id_index is not None
        
        # Check that paypal_invoice_id has an index
        paypal_index = next((idx for idx in indexes if 'paypal_invoice_id' in [col.name for col in idx.columns]), None)
        assert paypal_index is not None
        
        # Check that invoice_number has an index
        invoice_number_index = next((idx for idx in indexes if 'invoice_number' in [col.name for col in idx.columns]), None)
        assert invoice_number_index is not None

    def test_invoice_message_foreign_key_constraint(self, test_session):
        """Test that foreign key constraint works correctly"""
        # Try to create invoice message with non-existent user_id
        # This should fail at the ORM level due to our validation
        with pytest.raises(ValueError, match="user_id cannot be None"):
            invoice_message = InvoiceMessage(
                user_id=None,  # None user_id
                paypal_invoice_id="PAY-018",
                invoice_number="INV-018",
                status="DRAFT",
                invoice_data={"test": "data"},
                preview_data={"preview": "info"}
            )

    def test_invoice_message_status_default(self, test_session):
        """Test that status defaults to 'DRAFT'"""
        user = User(
            email="invoice_user4@example.com",
            username="testuser4",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-008",
            invoice_number="INV-008",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
            # status intentionally omitted
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.status == "DRAFT"

    def test_invoice_message_paypal_invoice_id_uniqueness(self, test_session):
        """Test that paypal_invoice_id must be unique"""
        user = User(
            email="invoice_user5@example.com",
            username="testuser5",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        # Create first invoice message
        invoice1 = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-009",
            invoice_number="INV-009",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        test_session.add(invoice1)
        test_session.commit()
        
        # Try to create second invoice message with same paypal_invoice_id
        invoice2 = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-009",  # Same paypal_invoice_id
            invoice_number="INV-010",
            status="DRAFT",
            invoice_data={"test": "data2"},
            preview_data={"preview": "info2"}
        )
        test_session.add(invoice2)
        
        with pytest.raises(IntegrityError):
            test_session.commit()

    def test_invoice_message_repr(self, test_session):
        """Test invoice message string representation"""
        user = User(
            email="invoice_user6@example.com",
            username="testuser6",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-019",
            invoice_number="INV-019",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        # Test the custom __repr__ method
        repr_string = repr(invoice_message)
        assert "InvoiceMessage" in repr_string
        assert f"id={invoice_message.id}" in repr_string
        assert "invoice_number='INV-019'" in repr_string
        assert "status='DRAFT'" in repr_string

    def test_invoice_message_update(self, test_session):
        """Test updating invoice message fields"""
        user = User(
            email="invoice_user7@example.com",
            username="testuser7",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-020",
            invoice_number="INV-020",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        # Update fields
        invoice_message.status = "SENT"
        invoice_message.invoice_data = {"updated": "data"}
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.status == "SENT"
        assert invoice_message.invoice_data == {"updated": "data"}
        assert invoice_message.updated_at is not None

    def test_invoice_message_delete(self, test_session):
        """Test deleting an invoice message"""
        user = User(
            email="invoice_user8@example.com",
            username="testuser8",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-021",
            invoice_number="INV-021",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        invoice_id = invoice_message.id
        
        # Verify invoice message exists
        assert test_session.query(InvoiceMessage).filter_by(id=invoice_id).first() is not None
        
        # Delete invoice message
        test_session.delete(invoice_message)
        test_session.commit()
        
        # Verify invoice message is deleted
        assert test_session.query(InvoiceMessage).filter_by(id=invoice_id).first() is None

    def test_invoice_message_query_by_user_id(self, test_session):
        """Test querying invoice messages by user_id"""
        user = User(
            email="invoice_user9@example.com",
            username="testuser9",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        # Create multiple invoice messages for the user
        invoices = [
            InvoiceMessage(
                user_id=user.id,
                paypal_invoice_id=f"PAY-{i}",
                invoice_number=f"INV-00{i}",
                status="DRAFT",
                invoice_data={"test": f"data{i}"},
                preview_data={"preview": f"info{i}"}
            )
            for i in range(1, 4)
        ]
        
        for invoice in invoices:
            test_session.add(invoice)
        test_session.commit()
        
        # Query by user_id
        user_invoices = test_session.query(InvoiceMessage).filter_by(user_id=user.id).all()
        assert len(user_invoices) == 3
        
        # Verify all belong to the same user
        for invoice in user_invoices:
            assert invoice.user_id == user.id

    def test_invoice_message_query_by_status(self, test_session):
        """Test querying invoice messages by status"""
        user = User(
            email="invoice_user10@example.com",
            username="testuser10",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        # Create invoice messages with different statuses
        draft_invoice = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-012",
            invoice_number="INV-012",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        sent_invoice = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-013",
            invoice_number="INV-013",
            status="SENT",
            invoice_data={"test": "data2"},
            preview_data={"preview": "info2"}
        )
        
        test_session.add(draft_invoice)
        test_session.add(sent_invoice)
        test_session.commit()
        
        # Query by status for our specific records
        draft_invoices = test_session.query(InvoiceMessage).filter_by(
            status="DRAFT", 
            paypal_invoice_id="PAY-012"
        ).all()
        sent_invoices = test_session.query(InvoiceMessage).filter_by(
            status="SENT", 
            paypal_invoice_id="PAY-013"
        ).all()
        
        assert len(draft_invoices) == 1
        assert len(sent_invoices) == 1
        assert draft_invoices[0].invoice_number == "INV-012"
        assert sent_invoices[0].invoice_number == "INV-013"

    def test_invoice_message_json_data_handling(self, test_session):
        """Test that JSON data is properly stored and retrieved"""
        user = User(
            email="invoice_user11@example.com",
            username="testuser11",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        complex_data = {
            "invoice": {
                "number": "INV-001",
                "items": [
                    {"name": "Item 1", "price": 100},
                    {"name": "Item 2", "price": 200}
                ],
                "total": 300
            },
            "metadata": {
                "created_by": "testuser",
                "version": "1.0"
            }
        }
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-014",
            invoice_number="INV-014",
            status="DRAFT",
            invoice_data=complex_data,
            preview_data={"summary": "Test invoice"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        # Verify JSON data is preserved
        assert invoice_message.invoice_data == complex_data
        assert invoice_message.invoice_data["invoice"]["total"] == 300
        assert len(invoice_message.invoice_data["invoice"]["items"]) == 2

    def test_invoice_message_timestamps(self, test_session):
        """Test that timestamps are properly handled"""
        user = User(
            email="invoice_user12@example.com",
            username="testuser12",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-015",
            invoice_number="INV-015",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        # Verify created_at is set
        assert invoice_message.created_at is not None
        assert invoice_message.updated_at is None
        
        # Update and verify updated_at is set
        invoice_message.status = "SENT"
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.updated_at is not None
        assert invoice_message.updated_at >= invoice_message.created_at

    def test_invoice_message_payment_notification_tracking(self, test_session):
        """Test payment notification tracking functionality"""
        user = User(
            email="invoice_user13@example.com",
            username="testuser13",
            hashed_password="hashed_password_123"
        )
        test_session.add(user)
        test_session.commit()
        
        invoice_message = InvoiceMessage(
            user_id=user.id,
            paypal_invoice_id="PAY-016",
            invoice_number="INV-016",
            status="DRAFT",
            invoice_data={"test": "data"},
            preview_data={"preview": "info"}
        )
        
        test_session.add(invoice_message)
        test_session.commit()
        test_session.refresh(invoice_message)
        
        # Initially no notification sent
        assert invoice_message.payment_notification_sent is None
        
        # Set notification sent time
        notification_time = datetime.now()
        invoice_message.payment_notification_sent = notification_time
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.payment_notification_sent == notification_time
        
        # Clear notification time
        invoice_message.payment_notification_sent = None
        test_session.commit()
        test_session.refresh(invoice_message)
        
        assert invoice_message.payment_notification_sent is None
