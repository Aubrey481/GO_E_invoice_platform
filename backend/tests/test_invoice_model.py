import pytest
from decimal import Decimal
from pydantic import ValidationError
from app.models.invoice_model import Invoice, InvoiceItem, InvoiceParty


class TestInvoiceItem:
    """Test cases for InvoiceItem model"""
    
    def test_invoice_item_creation(self):
        """Test InvoiceItem creation"""
        item = InvoiceItem(
            name="Test Service",
            quantity=2,
            unit_cost=Decimal("100.00"),
            description="Test description"
        )
        
        assert item.name == "Test Service"
        assert item.quantity == 2
        assert item.unit_cost == Decimal("100.00")
    
    def test_invoice_item_total_cost(self):
        """Test total cost calculation"""
        item = InvoiceItem(
            name="Test Service",
            quantity=3,
            unit_cost=Decimal("25.50"),
            description="Test description"
        )
        
        assert item.total_cost == Decimal("76.50")
    
    def test_invoice_item_validation_negative_quantity(self):
        """Test validation fails for negative quantity"""
        with pytest.raises(ValidationError):
            InvoiceItem(
                name="Test Service",
                quantity=-1,
                unit_cost=Decimal("100.00"),
                description="Test description"
            )
    
    def test_invoice_item_validation_negative_cost(self):
        """Test validation fails for negative unit cost"""
        with pytest.raises(ValidationError):
            InvoiceItem(
                name="Test Service",
                quantity=1,
                unit_cost=Decimal("-100.00"),
                description="Test description"
            )


class TestInvoiceParty:
    """Test cases for InvoiceParty model"""
    
    def test_invoice_party_creation(self):
        """Test InvoiceParty creation"""
        party = InvoiceParty(
            given_name="Test",
            surname="Company",
            abn="12345678901",
            contact_info="sb-07jii44254460@business.example.com"
        )
        
        assert party.given_name == "Test"
        assert party.surname == "Company"
        assert party.abn == "12345678901"
        assert party.contact_info == "sb-07jii44254460@business.example.com"
    
    def test_invoice_party_minimal(self):
        """Test InvoiceParty with only required fields"""
        party = InvoiceParty(given_name="Test", surname="Company")
        
        assert party.given_name == "Test"
        assert party.surname == "Company"
        assert party.abn is None
        assert party.contact_info is None
        assert party.email is None
    
    def test_invoice_party_validation_empty_name(self):
        """Test validation fails for empty name"""
        with pytest.raises(ValidationError):
            InvoiceParty(given_name="", surname="Company")


class TestInvoice:
    """Test cases for Invoice model"""
    
    def setup_method(self):
        """Setup test data"""
        self.supplier = InvoiceParty(
            given_name="Test",
            surname="Company",
            abn="12345678901",
            contact_info="sb-07jii44254460@business.example.com",
            email="sb-07jii44254460@business.example.com"
        )
        
        self.customer = InvoiceParty(
            given_name="Customer",
            surname="Name",
            contact_info="sb-043jdq44107539@personal.example.com",
            email="sb-043jdq44107539@personal.example.com"
        )
        
        self.items = [
            InvoiceItem(
                name="Test Service",
                quantity=2,
                unit_cost=Decimal("100.00"),
                description="Test description"
            )
        ]
        
        self.invoice = Invoice(
            invoice_number="INV-001",
            issue_date="2024-01-01",
            supplier=self.supplier,
            customer=self.customer,
            items=self.items,
            tax_percentage=Decimal("20.00")
        )
    
    def test_invoice_creation(self):
        """Test Invoice creation"""
        assert self.invoice.invoice_number == "INV-001"
        assert self.invoice.issue_date == "2024-01-01"
        assert self.invoice.supplier.given_name == "Test"
        assert self.invoice.supplier.surname == "Company"
        assert self.invoice.customer.given_name == "Customer"
        assert self.invoice.customer.surname == "Name"
        assert len(self.invoice.items) == 1
        assert self.invoice.tax_percentage == Decimal("20.00")
    
    def test_subtotal_calculation(self):
        """Test subtotal calculation"""
        assert self.invoice.subtotal == Decimal("200.00")  # 2 * 100.00
    
    def test_total_amount_calculation(self):
        """Test total amount calculation"""
        assert self.invoice.total_amount == Decimal("240.00")  # 200.00 + (20% of 200.00 = 40.00)
    
    def test_validation_success(self):
        """Test successful validation"""
        # If no ValidationError is raised, validation passed
        assert self.invoice.invoice_number == "INV-001"
    
    def test_validation_missing_invoice_number(self):
        """Test validation fails for empty invoice number"""
        with pytest.raises(ValidationError):
            Invoice(
                invoice_number="",
                issue_date="2024-01-01",
                supplier=self.supplier,
                customer=self.customer,
                items=self.items
            )
    
    def test_validation_no_items(self):
        """Test validation fails for empty items list"""
        with pytest.raises(ValidationError):
            Invoice(
                invoice_number="INV-001",
                issue_date="2024-01-01",
                supplier=self.supplier,
                customer=self.customer,
                items=[]
            )
    
    def test_validation_negative_tax(self):
        """Test validation fails for negative tax amount"""
        with pytest.raises(ValidationError):
            Invoice(
                invoice_number="INV-001",
                issue_date="2024-01-01",
                supplier=self.supplier,
                customer=self.customer,
                items=self.items,
                tax_percentage=Decimal("-10.00")
            )