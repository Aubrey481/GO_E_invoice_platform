# models/invoice_message_model.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import validates
from app.database import Base


class InvoiceMessage(Base):
    __tablename__ = "invoice_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)  # New: associate with user
    paypal_invoice_id = Column(String, unique=True, nullable=False, index=True)
    invoice_number = Column(String, nullable=False, index=True)
    status = Column(String, nullable=False, default="DRAFT")  # DRAFT, SENT, PAID, MARKED_AS_PAID
    
    # Invoice data (stored as JSON for flexibility)
    invoice_data = Column(JSON, nullable=False)
    
    # Preview data (same as preview route returns)
    preview_data = Column(JSON, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Notification tracking
    payment_notification_sent = Column(DateTime(timezone=True), nullable=True)  # Track when payment notification was sent
    
    def __init__(self, **kwargs):
        # Validate required fields during object creation
        if 'user_id' not in kwargs or kwargs['user_id'] is None:
            raise ValueError('user_id cannot be None')
        if 'paypal_invoice_id' not in kwargs or not kwargs['paypal_invoice_id'] or not str(kwargs['paypal_invoice_id']).strip():
            raise ValueError('paypal_invoice_id cannot be empty')
        if 'invoice_number' not in kwargs or not kwargs['invoice_number'] or not str(kwargs['invoice_number']).strip():
            raise ValueError('invoice_number cannot be empty')
        # Note: status has a default value, so we don't validate it here
        if 'invoice_data' not in kwargs or kwargs['invoice_data'] is None:
            raise ValueError('invoice_data cannot be None')
        if 'preview_data' not in kwargs or kwargs['preview_data'] is None:
            raise ValueError('preview_data cannot be None')
        
        # Set default values for fields that have them
        if 'status' not in kwargs:
            kwargs['status'] = "DRAFT"
        
        # Call parent constructor
        super().__init__(**kwargs)
    
    @validates('user_id')
    def validate_user_id(self, key, value):
        if value is None:
            raise ValueError('user_id cannot be None')
        return value
    
    @validates('paypal_invoice_id')
    def validate_paypal_invoice_id(self, key, value):
        if not value or not str(value).strip():
            raise ValueError('paypal_invoice_id cannot be empty')
        return str(value).strip()
    
    @validates('invoice_number')
    def validate_invoice_number(self, key, value):
        if not value or not str(value).strip():
            raise ValueError('invoice_number cannot be empty')
        return str(value).strip()
    
    @validates('status')
    def validate_status(self, key, value):
        if not value or not str(value).strip():
            raise ValueError('status cannot be empty')
        
        # Ensure only valid statuses are allowed
        valid_statuses = ['DRAFT', 'SENT', 'PAID', 'MARKED_AS_PAID']
        status_upper = str(value).strip().upper()
        
        if status_upper not in valid_statuses:
            raise ValueError(f'Invalid status: {value}. Must be one of: {", ".join(valid_statuses)}')
        
        # Always store status in uppercase
        return status_upper
    
    @validates('invoice_data')
    def validate_invoice_data(self, key, value):
        if value is None:
            raise ValueError('invoice_data cannot be None')
        return value
    
    @validates('preview_data')
    def validate_preview_data(self, key, value):
        if value is None:
            raise ValueError('preview_data cannot be None')
        return value
    
    def __repr__(self):
        return f"<InvoiceMessage(id={self.id}, invoice_number='{self.invoice_number}', status='{self.status}')>" 