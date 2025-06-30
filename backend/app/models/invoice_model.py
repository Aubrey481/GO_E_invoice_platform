from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, validator, computed_field


class InvoiceItem(BaseModel):
    """Invoice line item model"""
    name: str = Field(..., description="Item name")
    quantity: int = Field(..., gt=0, description="Item quantity")
    unit_cost: Decimal = Field(..., ge=0, description="Unit cost")
    description: Optional[str] = Field(None, description="Item description")
    
    @computed_field
    @property
    def total_cost(self) -> Decimal:
        """Calculate total cost for this item"""
        return self.quantity * self.unit_cost


class InvoiceParty(BaseModel):
    """Party information (supplier/customer) model"""
    name: str = Field(..., min_length=1, description="Party name")
    contact_info: Optional[str] = Field(None, description="Contact information")
    abn: Optional[str] = Field(None, description="Australian Business Number")
    address: Optional[str] = Field(None, description="Address")
    email: Optional[str] = Field(None, description="Email address")


class Invoice(BaseModel):
    """Main invoice model"""
    # Basic invoice information
    invoice_number: str = Field(..., min_length=1, description="Invoice number")
    issue_date: str = Field(..., description="Issue date")
    supplier: InvoiceParty = Field(..., description="Supplier information")
    customer: InvoiceParty = Field(..., description="Customer information")
    items: List[InvoiceItem] = Field(..., min_length=1, description="Invoice items")
    
    # Optional fields
    title: Optional[str] = Field(None, description="Invoice title")
    due_date: Optional[str] = Field(None, description="Due date")
    currency: str = Field("AUD", description="Currency code")
    tax_amount: Optional[Decimal] = Field(None, ge=0, description="Tax amount")
    notes: Optional[str] = Field(None, description="Additional notes")
    terms: Optional[str] = Field(None, description="Terms and conditions")
    
    @computed_field
    @property
    def subtotal(self) -> Decimal:
        """Calculate subtotal (before tax)"""
        return sum(item.total_cost for item in self.items)
    
    @computed_field
    @property
    def total_amount(self) -> Decimal:
        """Calculate total amount (including tax)"""
        subtotal = self.subtotal
        tax = self.tax_amount or Decimal('0')
        return subtotal + tax
    
    @validator('issue_date', 'due_date')
    def validate_date_format(cls, v):
        """Validate date format (basic validation)"""
        if v and len(v.strip()) == 0:
            raise ValueError('Date cannot be empty')
        return v
    
    class Config:
        """Pydantic configuration"""
        # Allow computed fields to be included in dict/json output
        extra = "forbid"
        validate_assignment = True