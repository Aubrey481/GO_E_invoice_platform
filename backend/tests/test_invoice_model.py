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
            unit_cost=Decimal("100.00")
        )
        
        assert item.name == "Test Service"
        assert item.quantity == 2
        assert item.unit_cost == Decimal("100.00")
    
    def test_invoice_item_total_cost(self):
        """Test total cost calculation"""
        item = InvoiceItem(
            name="Test Service",
            quantity=3,
            unit_cost=Decimal("25.50")
        )
        
        assert item.total_cost == Decimal("76.50")
    
    def test_invoice_item_validation_negative_quantity(self):
        """Test validation fails for negative quantity"""
        with pytest.raises(ValidationError):
            InvoiceItem(
                name="Test Service",
                quantity=-1,
                unit_cost=Decimal("100.00")
            )
    
    def test_invoice_item_validation_negative_cost(self):
        """Test validation fails for negative unit cost"""
        with pytest.raises(ValidationError):
            InvoiceItem(
                name="Test Service",
                quantity=1,
                unit_cost=Decimal("-100.00")
            )


class TestInvoiceParty:
    """Test cases for InvoiceParty model"""
    
    def test_invoice_party_creation(self):
        """Test InvoiceParty creation"""
        party = InvoiceParty(
            name="Test Company",
            abn="12345678901",
            contact_info="test@company.com"
        )
        
        assert party.name == "Test Company"
        assert party.abn == "12345678901"
        assert party.contact_info == "test@company.com"
    
    def test_invoice_party_minimal(self):
        """Test InvoiceParty with only required fields"""
        party = InvoiceParty(name="Test Company")
        
        assert party.name == "Test Company"
        assert party.abn is None
        assert party.contact_info is None
    
    def test_invoice_party_validation_empty_name(self):
        """Test validation fails for empty name"""
        with pytest.raises(ValidationError):
            InvoiceParty(name="")


class TestInvoice:
    """Test cases for Invoice model"""
    
    def setup_method(self):
        """Setup test data"""
        self.supplier = InvoiceParty(
            name="Test Company",
            abn="12345678901",
            contact_info="test@company.com"
        )
        
        self.customer = InvoiceParty(
            name="Customer Name",
            contact_info="customer@email.com"
        )
        
        self.items = [
            InvoiceItem(
                name="Test Service",
                quantity=2,
                unit_cost=Decimal("100.00")
            )
        ]
        
        self.invoice = Invoice(
            invoice_number="INV-001",
            issue_date="2024-01-01",
            supplier=self.supplier,
            customer=self.customer,
            items=self.items,
            tax_amount=Decimal("20.00")
        )
    
    def test_invoice_creation(self):
        """Test Invoice creation"""
        assert self.invoice.invoice_number == "INV-001"
        assert self.invoice.issue_date == "2024-01-01"
        assert self.invoice.supplier.name == "Test Company"
        assert self.invoice.customer.name == "Customer Name"
        assert len(self.invoice.items) == 1
        assert self.invoice.tax_amount == Decimal("20.00")
    
    def test_subtotal_calculation(self):
        """Test subtotal calculation"""
        assert self.invoice.subtotal == Decimal("200.00")  # 2 * 100.00
    
    def test_total_amount_calculation(self):
        """Test total amount calculation"""
        assert self.invoice.total_amount == Decimal("220.00")  # 200.00 + 20.00
    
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
                tax_amount=Decimal("-10.00")
            )