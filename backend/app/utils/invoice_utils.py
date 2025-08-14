import re
from typing import Dict
from decimal import Decimal, InvalidOperation
from app.models.invoice_model import Invoice, InvoiceItem, InvoiceParty, PaymentTerm

def is_valid_email(email):
    if not email:
        return False
    
    # Check for common invalid patterns
    if '@' not in email:
        return False
    
    parts = email.split('@')
    if len(parts) != 2:
        return False
    
    local_part, domain = parts
    
    # Check local part
    if not local_part or local_part.startswith('.') or local_part.endswith('.'):
        return False
    
    # Check for consecutive dots
    if '..' in local_part:
        return False
    
    # Check for spaces
    if ' ' in local_part:
        return False
    
    # Check domain
    if not domain or domain.startswith('.') or domain.endswith('.'):
        return False
    
    # Check for consecutive dots
    if '..' in domain:
        return False
    
    # Check for spaces
    if ' ' in domain:
        return False
    
    # Check if domain has at least one dot and valid TLD
    if '.' not in domain:
        return False
    
    # Basic pattern check
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def create_invoice_from_form_data(form_data: Dict) -> Invoice:
    # Helper to get non-empty string
    def get_non_empty(val):
        return val if val and str(val).strip() else None

    # Check invoice number first - handle None and empty string cases
    invoice_number = form_data.get('invoiceNumber')
    if not invoice_number or not str(invoice_number).strip():
        raise ValueError('Invoice number cannot be empty.')
    
    supplier_given_name = get_non_empty(form_data.get('supplierGivenName'))
    supplier_surname = get_non_empty(form_data.get('supplierSurname'))
    customer_given_name = get_non_empty(form_data.get('customerGivenName'))
    customer_surname = get_non_empty(form_data.get('customerSurname'))
    supplier_email = get_non_empty(form_data.get('supplierEmail') or form_data.get('contactInfo'))
    customer_email = get_non_empty(form_data.get('customerEmail') or form_data.get('customerContact'))

    # Raise error if any required name is missing
    if not supplier_given_name or not supplier_surname:
        raise ValueError('Supplier given name and surname are required and cannot be empty.')
    if not customer_given_name or not customer_surname:
        raise ValueError('Customer given name and surname are required and cannot be empty.')
    
    # Validate email formats
    if supplier_email and not is_valid_email(supplier_email):
        raise ValueError('Supplier email format is invalid.')
    if customer_email and not is_valid_email(customer_email):
        raise ValueError('Customer email format is invalid.')
    
    # Check if at least one email is provided
    if not supplier_email:
        raise ValueError('Supplier email is required.')
    if not customer_email:
        raise ValueError('Customer email is required.')

    supplier = InvoiceParty(
        given_name=supplier_given_name,
        surname=supplier_surname,
        contact_info=form_data.get('contactInfo'),
        abn=form_data.get('abn'),
        email=supplier_email,
    )
    customer = InvoiceParty(
        given_name=customer_given_name,
        surname=customer_surname,
        contact_info=form_data.get('customerContact'),
        abn=None,
        email=customer_email,
    )

    # Support multiple items if present
    items = []
    if 'items' in form_data and isinstance(form_data['items'], list) and form_data['items']:
        for item_data in form_data['items']:
            item_name = item_data.get('name') or item_data.get('description', '')
            if not item_name or not item_name.strip():
                raise ValueError('Item description is required.')
            
            # Validate quantity
            quantity = item_data.get('quantity', 1)
            try:
                quantity = int(quantity)
            except (ValueError, TypeError):
                raise ValueError('Item quantity must be a valid number.')
            
            if quantity <= 0:
                raise ValueError('Item quantity must be greater than 0.')
            
            # Validate unit price
            unit_price = item_data.get('unit_cost', item_data.get('unitPrice', '0'))
            try:
                unit_cost = Decimal(str(unit_price))
            except (ValueError, TypeError, InvalidOperation):
                raise ValueError('Item unit price must be a valid number.')
            
            if unit_cost <= 0:
                raise ValueError('Item unit price must be greater than 0.')
            
            items.append(InvoiceItem(
                name=item_name,
                quantity=quantity,
                unit_cost=unit_cost,
                description=item_data.get('description', '')
            ))
    else:
        # Fallback to single item from flat form data
        item_name = form_data.get('description', '')
        if not item_name or not item_name.strip():
            raise ValueError('Item description is required.')
        
        # Validate quantity
        quantity = form_data.get('quantity', 1)
        try:
            quantity = int(quantity)
        except (ValueError, TypeError):
            raise ValueError('Item quantity must be a valid number.')
        
        if quantity <= 0:
            raise ValueError('Item quantity must be greater than 0.')
        
        # Validate unit price
        unit_price = form_data.get('unitPrice', '0')
        try:
            unit_cost = Decimal(str(unit_price))
        except (ValueError, TypeError, InvalidOperation):
            raise ValueError('Item unit price must be a valid number.')
        
        if unit_cost <= 0:
            raise ValueError('Item unit price must be greater than 0.')
        
        items.append(InvoiceItem(
            name=item_name,
            quantity=quantity,
            unit_cost=unit_cost,
            description=form_data.get('description', '')
        ))

    # Parse tax amount
    tax_percentage = None
    if form_data.get('gst'):
        try:
            tax_percentage = Decimal(str(form_data.get('gst')))
        except (ValueError, TypeError, InvalidOperation):
            raise ValueError('Tax percentage must be a valid number.')
        
        if tax_percentage < 0:
            raise ValueError('Tax percentage cannot be negative.')

    # Validate invoice date
    issue_date = form_data.get('issueDate', '')
    if not issue_date or not issue_date.strip():
        raise ValueError('Invoice date is required.')
    
    payment_term = None
    term_type = form_data.get('termType')
    if term_type:
        payment_term = PaymentTerm(
            term_type=term_type,
            due_date=form_data.get('dueDate') or None
        )

    return Invoice(
        invoice_number=invoice_number,
        issue_date=issue_date,
        supplier=supplier,
        customer=customer,
        items=items,
        currency=form_data.get('currency', 'AUD'),
        notes=form_data.get('invoiceNote') or None,
        tax_percentage=tax_percentage,
        terms=form_data.get('terms', '') or None,
        payment_term=payment_term
    )





def create_preview_data(invoice: Invoice) -> Dict:
    """Create preview data from Invoice"""
    return {
        'invoice_number': invoice.invoice_number,
        'issue_date': invoice.issue_date,
        'supplier': f"{invoice.supplier.given_name} {invoice.supplier.surname}",
        'supplier_email': invoice.supplier.email or '',
        'supplier_abn': invoice.supplier.abn or '',
        'customer': f"{invoice.customer.given_name} {invoice.customer.surname}",
        'customer_email': invoice.customer.email or '',
        'items': [
            {
                'description': item.name,
                'quantity': item.quantity,
                'unit_price': float(item.unit_cost)
            } for item in invoice.items
        ],
        'subtotal': float(invoice.subtotal),
        'gst': float(invoice.tax_percentage or 0),
        'total': float(invoice.total_amount),
        'payment_term': {
            'term_type': invoice.payment_term.term_type,
            'due_date': invoice.payment_term.due_date
        } if invoice.payment_term else None,
        'notes': invoice.notes or '',
        'terms': invoice.terms or '',
        
    }