from typing import Optional, List
from decimal import Decimal, ROUND_HALF_UP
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

class PaymentTerm(BaseModel):
    term_type: str = Field(..., description="Payment term type (e.g. NET_10, NET_30, etc.)")
    due_date: Optional[str] = Field(None, description="Due date if applicable")

# class PartyAddress(BaseModel):
#     address_line_1: str
#     address_line_2: Optional[str] = None
#     admin_area_2: Optional[str] = None  # City
#     admin_area_1: Optional[str] = None  # State
#     postal_code: Optional[str] = None
#     country_code: str = "AU"

class InvoiceParty(BaseModel):
    """Party information (supplier/customer) model"""
    given_name: str = Field(..., min_length=1, description="First name")
    surname: str = Field(..., min_length=1, description="Last name")
    contact_info: Optional[str] = Field(None, description="Contact information")
    abn: Optional[str] = Field(None, description="Australian Business Number")
    #address: Optional[PartyAddress] = Field(None, description="Address")
    email: Optional[str] = Field(None, description="Email address")
    @property
    def full_name(self) -> str:
        return f"{self.given_name} {self.surname}"

class Invoice(BaseModel):
    """Main invoice model"""
    # Basic invoice information
    invoice_number: str = Field(..., min_length=1, description="Invoice number")
    issue_date: str = Field(..., description="Issue date")
    supplier: InvoiceParty = Field(..., description="Supplier information")
    customer: InvoiceParty = Field(..., description="Customer information")
    items: List[InvoiceItem] = Field(..., min_length=1, description="Invoice items")
    
    # Optional fields
    # title: Optional[str] = Field(None, description="Invoice title")
    
    currency: str = Field("AUD", description="Currency code")
    tax_percentage: Optional[Decimal] = Field(None, ge=0, description="Tax percentage")
    notes: Optional[str] = Field(None, description="Additional notes")
    terms: Optional[str] = Field(None, description="Terms and conditions")
    payment_term: Optional[PaymentTerm] = Field(None, description="Payment term details")

    @computed_field
    @property
    def subtotal(self) -> Decimal:
        """Calculate subtotal (before tax)"""
        return sum(item.total_cost for item in self.items)
    
    @computed_field
    @property
    def total_amount(self) -> Decimal:
        """Calculate total amount (including tax percentage)"""
        subtotal = self.subtotal
        tax = Decimal(subtotal * self.tax_percentage * Decimal('0.01')) if self.tax_percentage is not None else Decimal('0')
        amount = subtotal + tax
        return amount.quantize(Decimal('0.00'), rounding=ROUND_HALF_UP)
    
    @validator('issue_date')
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