from typing import Dict
from decimal import Decimal
from app.models.invoice_model import Invoice, InvoiceItem, InvoiceParty, PaymentTerm


# def format_party_address(party: InvoiceParty) -> str:
#     """Format party information for invoice display"""
#     parts = []

#     full_name = f"{party.given_name} {party.surname}".strip()
#     if full_name:
#         parts.append(full_name)

#     if party.abn:
#         parts.append(f"ABN: {party.abn}")

#     if party.contact_info:
#         parts.append(f"Contact: {party.contact_info}")

#     if party.address:
#         addr = party.address
#         address_lines = [
#             addr.address_line_1,
#             addr.address_line_2,
#             f"{addr.admin_area_2}, {addr.admin_area_1} {addr.postal_code}",
#             addr.country_code
#         ]
#         parts.append('\n'.join(filter(None, address_lines)))

#     return '\n'.join(parts) if parts else full_name



def create_invoice_from_form_data(form_data: Dict) -> Invoice:
    print("[DEBUG] create_invoice_from_form_data received:", form_data)
    # Helper to get non-empty string
    def get_non_empty(val):
        return val if val and str(val).strip() else None

    supplier_given_name = get_non_empty(form_data.get('supplierGivenName'))
    supplier_surname = get_non_empty(form_data.get('supplierSurname'))
    customer_given_name = get_non_empty(form_data.get('customerGivenName'))
    customer_surname = get_non_empty(form_data.get('customerSurname'))

    # Raise error if any required name is missing
    if not supplier_given_name or not supplier_surname:
        raise ValueError('Supplier given name and surname are required and cannot be empty.')
    if not customer_given_name or not customer_surname:
        raise ValueError('Customer given name and surname are required and cannot be empty.')

    supplier = InvoiceParty(
        given_name=supplier_given_name,
        surname=supplier_surname,
        contact_info=form_data.get('contactInfo'),
        abn=form_data.get('abn'),
        email=form_data.get('supplierEmail') or form_data.get('contactInfo'),
    )
    customer = InvoiceParty(
        given_name=customer_given_name,
        surname=customer_surname,
        contact_info=form_data.get('customerContact'),
        abn=None,
        email=form_data.get('customerEmail') or form_data.get('customerContact'),
    )

    # Support multiple items if present
    items = []
    if 'items' in form_data and isinstance(form_data['items'], list) and form_data['items']:
        for item_data in form_data['items']:
            items.append(InvoiceItem(
                name=item_data.get('name') or item_data.get('description', ''),
                quantity=int(item_data.get('quantity', 1)),
                unit_cost=Decimal(str(item_data.get('unit_cost', item_data.get('unitPrice', '0')))),
                description=item_data.get('description', '')
            ))
    else:
        # Fallback to single item from flat form data
        items.append(InvoiceItem(
            name=form_data.get('description', ''),
            quantity=int(form_data.get('quantity', 1)),
            unit_cost=Decimal(str(form_data.get('unitPrice', '0'))),
            description=form_data.get('description', '')
        ))

    # Parse tax amount
    tax_percentage = None
    if form_data.get('gst'):
        try:
            tax_percentage = Decimal(str(form_data.get('gst')))
        except (ValueError, TypeError):
            tax_percentage = None
    
    payment_term = None
    term_type = form_data.get('termType')
    if term_type:
        payment_term = PaymentTerm(
            term_type=term_type,
            due_date=form_data.get('dueDate') or None
        )

    return Invoice(
        invoice_number=form_data.get('invoiceNumber', ''),
        issue_date=form_data.get('issueDate', ''),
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