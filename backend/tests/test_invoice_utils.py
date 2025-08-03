import pytest
from decimal import Decimal
from app.utils.invoice_utils import create_invoice_from_form_data, create_preview_data
from app.models.invoice_model import Invoice, InvoiceParty, InvoiceItem, PaymentTerm


class TestInvoiceUtils:
    """Test cases for Invoice Utils"""
    
    def setup_method(self):
        """Setup test data"""
        self.valid_form_data = {
            'supplierGivenName': 'Test',
            'supplierSurname': 'Company',
            'customerGivenName': 'John',
            'customerSurname': 'Doe',
            'contactInfo': 'sb-07jii44254460@business.example.com',
            'abn': '12345678901',
            'supplierEmail': 'supplier@example.com',
            'customerContact': 'sb-043jdq44107539@personal.example.com',
            'customerEmail': 'customer@example.com',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '2',
            'unitPrice': '100.00',
            'gst': '20.00',
            'currency': 'AUD',
            'invoiceNote': 'Test notes',
            'terms': 'Test terms'
        }
    
    def test_create_invoice_from_form_data_success(self):
        """Test successful invoice creation from form data"""
        invoice = create_invoice_from_form_data(self.valid_form_data)
        
        assert isinstance(invoice, Invoice)
        assert invoice.invoice_number == 'INV-001'
        assert invoice.supplier.given_name == 'Test'
        assert invoice.supplier.surname == 'Company'
        assert invoice.customer.given_name == 'John'
        assert invoice.customer.surname == 'Doe'
        assert len(invoice.items) == 1
        assert invoice.items[0].name == 'Test Service'
        assert invoice.items[0].quantity == 2
        assert float(invoice.items[0].unit_cost) == 100.00
        assert float(invoice.tax_percentage) == 20.00
    
    def test_create_invoice_from_form_data_missing_required_fields(self):
        """Test invoice creation with missing required fields"""
        invalid_data = {
            'supplierGivenName': 'Test',
            # Missing supplierSurname
            'customerGivenName': 'John',
            # Missing customerSurname
            'invoiceNumber': 'INV-001'
        }
        
        with pytest.raises(ValueError, match="Supplier given name and surname are required"):
            create_invoice_from_form_data(invalid_data)
    
    def test_create_invoice_from_form_data_empty_names(self):
        """Test invoice creation with empty names"""
        data_empty_names = {
            'supplierGivenName': '',
            'supplierSurname': '',
            'customerGivenName': '',
            'customerSurname': '',
            'invoiceNumber': 'INV-001',
            'description': 'Test Service',
            'quantity': '1',
            'unitPrice': '100.00'
        }
        
        with pytest.raises(ValueError, match="Supplier given name and surname are required"):
            create_invoice_from_form_data(data_empty_names)
    
    def test_create_invoice_from_form_data_with_payment_term(self):
        """Test invoice creation with payment term"""
        data_with_payment_term = self.valid_form_data.copy()
        data_with_payment_term.update({
            'termType': 'NET_30',
            'dueDate': '2024-02-01'
        })
        
        invoice = create_invoice_from_form_data(data_with_payment_term)
        
        assert invoice.payment_term is not None
        assert invoice.payment_term.term_type == 'NET_30'
        assert invoice.payment_term.due_date == '2024-02-01'
    
    def test_create_invoice_from_form_data_multiple_items(self):
        """Test invoice creation with multiple items"""
        data_multiple_items = self.valid_form_data.copy()
        data_multiple_items['items'] = [
            {
                'name': 'Service 1',
                'quantity': '1',
                'unit_cost': '50.00',
                'description': 'First service'
            },
            {
                'name': 'Service 2',
                'quantity': '2',
                'unit_cost': '25.00',
                'description': 'Second service'
            }
        ]
        
        invoice = create_invoice_from_form_data(data_multiple_items)
        
        assert len(invoice.items) == 2
        assert invoice.items[0].name == 'Service 1'
        assert invoice.items[0].quantity == 1
        assert float(invoice.items[0].unit_cost) == 50.00
        assert invoice.items[1].name == 'Service 2'
        assert invoice.items[1].quantity == 2
        assert float(invoice.items[1].unit_cost) == 25.00
    
    def test_create_invoice_from_form_data_invalid_tax(self):
        """Test invoice creation with invalid tax amount"""
        data_invalid_tax = self.valid_form_data.copy()
        data_invalid_tax['gst'] = 'invalid'
        
        invoice = create_invoice_from_form_data(data_invalid_tax)
        
        # Should handle invalid tax gracefully
        assert invoice.tax_percentage is None
    
    def test_create_invoice_from_form_data_empty_values(self):
        """Test invoice creation with empty optional values"""
        data_empty_values = {
            'supplierGivenName': 'Test',
            'supplierSurname': 'Company',
            'customerGivenName': 'John',
            'customerSurname': 'Doe',
            'contactInfo': '',
            'abn': '',
            'supplierEmail': '',
            'customerContact': '',
            'customerEmail': '',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '2',
            'unitPrice': '100.00',
            'gst': '20.00',
            'currency': 'AUD',
            'invoiceNote': '',
            'terms': ''
        }
        
        invoice = create_invoice_from_form_data(data_empty_values)
        
        assert invoice.supplier.contact_info == ''
        assert invoice.supplier.abn == ''
        assert invoice.supplier.email == ''
        assert invoice.customer.contact_info == ''
        assert invoice.customer.email == ''
    
    def test_create_preview_data_success(self):
        """Test successful preview data creation"""
        invoice = create_invoice_from_form_data(self.valid_form_data)
        preview_data = create_preview_data(invoice)
        
        assert preview_data['invoice_number'] == 'INV-001'
        assert preview_data['supplier'] == 'Test Company'
        assert preview_data['customer'] == 'John Doe'
        assert len(preview_data['items']) == 1
        assert preview_data['items'][0]['description'] == 'Test Service'
        assert preview_data['items'][0]['quantity'] == 2
        assert preview_data['items'][0]['unit_price'] == 100.0
        assert preview_data['subtotal'] == 200.0  # 2 * 100
        assert preview_data['gst'] == 20.0
        assert preview_data['total'] == 240.0  # 200 + 20% GST
    
    def test_create_preview_data_empty_supplier_customer(self):
        """Test preview data creation with empty supplier/customer names"""
        # Create invoice with minimal data
        minimal_data = {
            'supplierGivenName': 'Test',
            'supplierSurname': 'Company',
            'customerGivenName': 'John',
            'customerSurname': 'Doe',
            'invoiceNumber': 'INV-001',
            'issueDate': '2024-01-01',
            'description': 'Test Service',
            'quantity': '1',
            'unitPrice': '100.00'
        }
        
        invoice = create_invoice_from_form_data(minimal_data)
        preview_data = create_preview_data(invoice)
        
        assert preview_data['supplier'] == 'Test Company'
        assert preview_data['customer'] == 'John Doe'
        assert preview_data['supplier_email'] == ''
        assert preview_data['customer_email'] == ''
    
    def test_create_preview_data_multiple_items(self):
        """Test preview data creation with multiple items"""
        data_multiple_items = self.valid_form_data.copy()
        data_multiple_items['items'] = [
            {
                'name': 'Service 1',
                'quantity': '3',
                'unit_cost': '25.00',
                'description': 'First service'
            },
            {
                'name': 'Service 2',
                'quantity': '2',
                'unit_cost': '50.00',
                'description': 'Second service'
            },
            {
                'name': 'Service 3',
                'quantity': '1',
                'unit_cost': '100.00',
                'description': 'Third service'
            }
        ]
        
        invoice = create_invoice_from_form_data(data_multiple_items)
        preview_data = create_preview_data(invoice)
        
        assert len(preview_data['items']) == 3
        assert preview_data['subtotal'] == 275.0  # (3*25) + (2*50) + (1*100)
        assert preview_data['gst'] == 20.0
        assert preview_data['total'] == 330.0  # 275 + 20% GST
    
    def test_create_preview_data_zero_tax(self):
        """Test preview data creation with zero tax"""
        data_zero_tax = self.valid_form_data.copy()
        data_zero_tax['gst'] = '0'
        
        invoice = create_invoice_from_form_data(data_zero_tax)
        preview_data = create_preview_data(invoice)
        
        assert preview_data['gst'] == 0.0
        assert preview_data['total'] == preview_data['subtotal']  # No tax added
    
    def test_create_preview_data_no_tax(self):
        """Test preview data creation with no tax"""
        data_no_tax = self.valid_form_data.copy()
        data_no_tax.pop('gst', None)
        
        invoice = create_invoice_from_form_data(data_no_tax)
        preview_data = create_preview_data(invoice)
        
        assert preview_data['gst'] == 0.0
        assert preview_data['total'] == preview_data['subtotal']  # No tax added
    
    def test_create_preview_data_with_payment_term(self):
        """Test preview data creation with payment term"""
        data_with_payment_term = self.valid_form_data.copy()
        data_with_payment_term.update({
            'termType': 'NET_30',
            'dueDate': '2024-02-01'
        })
        
        invoice = create_invoice_from_form_data(data_with_payment_term)
        preview_data = create_preview_data(invoice)
        
        assert preview_data['payment_term']['term_type'] == 'NET_30'
        assert preview_data['payment_term']['due_date'] == '2024-02-01'
    
    def test_create_preview_data_no_payment_term(self):
        """Test preview data creation without payment term"""
        invoice = create_invoice_from_form_data(self.valid_form_data)
        preview_data = create_preview_data(invoice)
        
        assert preview_data['payment_term'] is None 