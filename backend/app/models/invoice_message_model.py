# models/invoice_message_model.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, ForeignKey
from sqlalchemy.sql import func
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
    
    def __repr__(self):
        return f"<InvoiceMessage(id={self.id}, invoice_number='{self.invoice_number}', status='{self.status}')>" 