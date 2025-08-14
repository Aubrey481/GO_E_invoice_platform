import pytest
from decimal import Decimal
from app.utils.invoice_utils import (
    is_valid_email, 
    create_invoice_from_form_data, 
    create_preview_data
)
from app.models.invoice_model import Invoice, InvoiceItem, InvoiceParty, PaymentTerm


class TestInvoiceUtils:
    """Test cases for invoice utility functions"""

    def test_is_valid_email_valid_emails(self):
        """Test that is_valid_email returns True for valid emails"""
        valid_emails = [
            "user@domain.com",
            "user.name@domain.com",
            "user-name@domain.com",
            "123@numbers.com",
            "user@sub.domain.com",
            "user@domain.co.uk",
            "user@domain-name.com",
            "test@example.org",
            "admin@company.com.au"
        ]
        
        for email in valid_emails:
            assert is_valid_email(email), f"Email {email} should be valid"

    def test_is_valid_email_invalid_emails(self):
        """Test that is_valid_email returns False for invalid emails"""
        invalid_emails = [
            "",  # Empty string
            None,  # None value
            "invalid-email",  # No @ symbol
            "@domain.com",  # No local part
            "user@",  # No domain part
            "user@@domain.com",  # Double @
            "user@.domain.com",  # Domain starts with dot
            "user@domain.com.",  # Domain ends with dot
            "user..name@domain.com",  # Consecutive dots in local part
            "user@domain..com",  # Consecutive dots in domain
            ".user@domain.com",  # Local part starts with dot
            "user.@domain.com",  # Local part ends with dot
            "user name@domain.com",  # Space in local part
            "user@domain name.com",  # Space in domain
        ]
        
        for email in invalid_emails:
            assert not is_valid_email(email), f"Email {email} should be invalid"

    def test_create_invoice_from_form_data_valid_data(self):
        """Test creating invoice from valid form data"""
        form_data = {
            'invoiceNumber': 'INV-001',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Web Development Services',
            'quantity': 10,
            'unitPrice': '100.00',
            'gst': '10.00',
            'issueDate': '2024-01-15',
            'currency': 'AUD',
            'invoiceNote': 'Payment due in 30 days',
            'terms': 'Net 30',
            'termType': 'Net',
            'dueDate': '2024-02-14'
        }
        
        invoice = create_invoice_from_form_data(form_data)
        
        assert isinstance(invoice, Invoice)
        assert invoice.invoice_number == 'INV-001'
        assert invoice.issue_date == '2024-01-15'
        assert invoice.currency == 'AUD'
        assert invoice.notes == 'Payment due in 30 days'
        assert invoice.terms == 'Net 30'
        
        # Check supplier
        assert invoice.supplier.given_name == 'John'
        assert invoice.supplier.surname == 'Doe'
        assert invoice.supplier.email == 'john@example.com'
        
        # Check customer
        assert invoice.customer.given_name == 'Jane'
        assert invoice.customer.surname == 'Smith'
        assert invoice.customer.email == 'jane@example.com'
        
        # Check items
        assert len(invoice.items) == 1
        item = invoice.items[0]
        assert item.name == 'Web Development Services'
        assert item.quantity == 10
        assert item.unit_cost == Decimal('100.00')
        
        # Check tax
        assert invoice.tax_percentage == Decimal('10.00')
        
        # Check payment term
        assert invoice.payment_term is not None
        assert invoice.payment_term.term_type == 'Net'
        assert invoice.payment_term.due_date == '2024-02-14'

    def test_create_invoice_from_form_data_with_items_list(self):
        """Test creating invoice from form data with items list"""
        form_data = {
            'invoiceNumber': 'INV-002',
            'supplierGivenName': 'Alice',
            'supplierSurname': 'Johnson',
            'customerGivenName': 'Bob',
            'customerSurname': 'Brown',
            'supplierEmail': 'alice@example.com',
            'customerEmail': 'bob@example.com',
            'items': [
                {
                    'name': 'Design Services',
                    'quantity': 5,
                    'unit_cost': '75.00',
                    'description': 'Logo and website design'
                },
                {
                    'name': 'Development Services',
                    'quantity': 20,
                    'unit_cost': '50.00',
                    'description': 'Frontend development'
                }
            ],
            'issueDate': '2024-01-20',
            'currency': 'USD'
        }
        
        invoice = create_invoice_from_form_data(form_data)
        
        assert len(invoice.items) == 2
        
        # Check first item
        item1 = invoice.items[0]
        assert item1.name == 'Design Services'
        assert item1.quantity == 5
        assert item1.unit_cost == Decimal('75.00')
        assert item1.description == 'Logo and website design'
        
        # Check second item
        item2 = invoice.items[1]
        assert item2.name == 'Development Services'
        assert item2.quantity == 20
        assert item2.unit_cost == Decimal('50.00')
        assert item2.description == 'Frontend development'

    def test_create_invoice_from_form_data_missing_invoice_number(self):
        """Test that missing invoice number raises ValueError"""
        form_data = {
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Invoice number cannot be empty'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_empty_invoice_number(self):
        """Test that empty invoice number raises ValueError"""
        form_data = {
            'invoiceNumber': '',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Invoice number cannot be empty'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_missing_supplier_name(self):
        """Test that missing supplier name raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-003',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Supplier given name and surname are required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_missing_customer_name(self):
        """Test that missing customer name raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-004',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Customer given name and surname are required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_missing_supplier_email(self):
        """Test that missing supplier email raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-005',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Supplier email is required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_missing_customer_email(self):
        """Test that missing customer email raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-006',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Customer email is required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_invalid_supplier_email(self):
        """Test that invalid supplier email raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-007',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'invalid-email',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Supplier email format is invalid'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_invalid_customer_email(self):
        """Test that invalid customer email raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-008',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'invalid-email',
            'description': 'Services',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Customer email format is invalid'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_missing_description(self):
        """Test that missing description raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-009',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Item description is required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_empty_description(self):
        """Test that empty description raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-010',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': '',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Item description is required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_invalid_quantity(self):
        """Test that invalid quantity raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-011',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'quantity': 'invalid',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Item quantity must be a valid number'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_zero_quantity(self):
        """Test that zero quantity raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-012',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'quantity': 0,
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Item quantity must be greater than 0'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_invalid_unit_price(self):
        """Test that invalid unit price raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-013',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'unitPrice': 'invalid',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Item unit price must be a valid number'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_zero_unit_price(self):
        """Test that zero unit price raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-014',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'unitPrice': '0.00',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Item unit price must be greater than 0'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_negative_tax(self):
        """Test that negative tax raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-015',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'quantity': 1,
            'unitPrice': '100.00',
            'gst': '-10.00',
            'issueDate': '2024-01-15'
        }
        
        with pytest.raises(ValueError, match='Tax percentage cannot be negative'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_missing_issue_date(self):
        """Test that missing issue date raises ValueError"""
        form_data = {
            'invoiceNumber': 'INV-016',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'description': 'Services',
            'quantity': 1,
            'unitPrice': '100.00'
        }
        
        with pytest.raises(ValueError, match='Invoice date is required'):
            create_invoice_from_form_data(form_data)

    def test_create_invoice_from_form_data_with_abn(self):
        """Test creating invoice with ABN field"""
        form_data = {
            'invoiceNumber': 'INV-017',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'abn': '12345678901',
            'description': 'Services',
            'quantity': 1,
            'unitPrice': '100.00',
            'issueDate': '2024-01-15'
        }
        
        invoice = create_invoice_from_form_data(form_data)
        assert invoice.supplier.abn == '12345678901'

    def test_create_invoice_from_form_data_with_contact_info(self):
        """Test creating invoice with contact info fields"""
        form_data = {
            'invoiceNumber': 'INV-018',
            'supplierGivenName': 'John',
            'supplierSurname': 'Doe',
            'customerGivenName': 'Jane',
            'customerSurname': 'Smith',
            'supplierEmail': 'john@example.com',
            'customerEmail': 'jane@example.com',
            'contactInfo': 'Phone: 123-456-7890',
            'customerContact': 'Phone: 098-765-4321',
            'description': 'Services',
            'quantity': 1,
            'unitPrice': '100.00',
            'issueDate': '2024-01-15'
        }
        
        invoice = create_invoice_from_form_data(form_data)
        assert invoice.supplier.contact_info == 'Phone: 123-456-7890'
        assert invoice.customer.contact_info == 'Phone: 098-765-4321'

    def test_create_preview_data(self):
        """Test creating preview data from invoice"""
        # Create a mock invoice
        supplier = InvoiceParty(
            given_name="John",
            surname="Doe",
            email="john@example.com",
            abn="12345678901"
        )
        
        customer = InvoiceParty(
            given_name="Jane",
            surname="Smith",
            email="jane@example.com"
        )
        
        items = [
            InvoiceItem(
                name="Web Development",
                quantity=10,
                unit_cost=Decimal("100.00"),
                description="Website development services"
            )
        ]
        
        payment_term = PaymentTerm(
            term_type="Net",
            due_date="2024-02-14"
        )
        
        invoice = Invoice(
            invoice_number="INV-001",
            issue_date="2024-01-15",
            supplier=supplier,
            customer=customer,
            items=items,
            currency="AUD",
            notes="Payment due in 30 days",
            tax_percentage=Decimal("10.00"),
            terms="Net 30",
            payment_term=payment_term
        )
        
        preview_data = create_preview_data(invoice)
        
        assert preview_data['invoice_number'] == "INV-001"
        assert preview_data['issue_date'] == "2024-01-15"
        assert preview_data['supplier'] == "John Doe"
        assert preview_data['supplier_email'] == "john@example.com"
        assert preview_data['supplier_abn'] == "12345678901"
        assert preview_data['customer'] == "Jane Smith"
        assert preview_data['customer_email'] == "jane@example.com"
        # Note: currency is not returned by create_preview_data
        assert preview_data['notes'] == "Payment due in 30 days"
        assert preview_data['terms'] == "Net 30"
        
        # Check items
        assert len(preview_data['items']) == 1
        item = preview_data['items'][0]
        assert item['description'] == "Web Development"
        assert item['quantity'] == 10
        assert item['unit_price'] == 100.0
        
        # Check payment term
        assert preview_data['payment_term']['term_type'] == "Net"
        assert preview_data['payment_term']['due_date'] == "2024-02-14"
        
        # Check calculated values
        assert preview_data['subtotal'] == 1000.0
        assert preview_data['gst'] == 10.0
        assert preview_data['total'] == 1100.0
        # Note: currency is not returned by create_preview_data

    def test_create_preview_data_no_payment_term(self):
        """Test creating preview data from invoice without payment term"""
        supplier = InvoiceParty(
            given_name="John",
            surname="Doe",
            email="john@example.com"
        )
        
        customer = InvoiceParty(
            given_name="Jane",
            surname="Smith",
            email="jane@example.com"
        )
        
        items = [
            InvoiceItem(
                name="Services",
                quantity=1,
                unit_cost=Decimal("50.00")
            )
        ]
        
        invoice = Invoice(
            invoice_number="INV-002",
            issue_date="2024-01-15",
            supplier=supplier,
            customer=customer,
            items=items,
            currency="USD"
        )
        
        preview_data = create_preview_data(invoice)
        
        assert preview_data['payment_term'] is None
        assert preview_data['notes'] == ""
        assert preview_data['terms'] == ""
