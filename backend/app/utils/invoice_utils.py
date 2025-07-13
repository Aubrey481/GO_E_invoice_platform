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
    """Create Invoice from form data"""
    # Handle frontend field name mismatches with hardcoded fallbacks
    supplier_given_name = form_data.get('supplierGivenName') or form_data.get('supplierName', '').split()[0] if form_data.get('supplierName') else 'Default'
    supplier_surname = form_data.get('supplierSurname') or ' '.join(form_data.get('supplierName', '').split()[1:]) if form_data.get('supplierName') and len(form_data.get('supplierName', '').split()) > 1 else 'Supplier'
    
    customer_given_name = form_data.get('customerGivenName') or form_data.get('customerName', '').split()[0] if form_data.get('customerName') else 'Default'
    customer_surname = form_data.get('customerSurname') or ' '.join(form_data.get('customerName', '').split()[1:]) if form_data.get('customerName') and len(form_data.get('customerName', '').split()) > 1 else 'Customer'
    
    supplier = InvoiceParty(
        given_name=supplier_given_name,
        surname=supplier_surname,
        contact_info=form_data.get('contactInfo'),
        abn=form_data.get('abn'),
        email=form_data.get('supplierEmail') or form_data.get('contactInfo'),
        # address=PartyAddress(
        #     address_line_1=form_data.get('supplierAddress1', ''),
        #     address_line_2=form_data.get('supplierAddress2', ''),
        #     admin_area_2=form_data.get('supplierCity', ''),
        #     admin_area_1=form_data.get('supplierState', ''),
        #     postal_code=form_data.get('supplierPostcode', ''),
        #     country_code=form_data.get('supplierCountry', 'AU')
        # )
    )
    customer = InvoiceParty(
        given_name=customer_given_name,
        surname=customer_surname,
        contact_info=form_data.get('customerContact'),
        abn=None,
        email=form_data.get('customerEmail') or form_data.get('customerContact'),
        # address=PartyAddress(
        #     address_line_1=form_data.get('customerAddress1', ''),
        #     address_line_2=form_data.get('customerAddress2', ''),
        #     admin_area_2=form_data.get('customerCity', ''),
        #     admin_area_1=form_data.get('customerState', ''),
        #     postal_code=form_data.get('customerPostcode', ''),
        #     country_code=form_data.get('customerCountry', 'AU')
        # )
    )
    
    # Create single item from form data
    item = InvoiceItem(
        name=form_data.get('description', ''),
        quantity=int(form_data.get('quantity', 1)),
        unit_cost=Decimal(str(form_data.get('unitPrice', '0'))),
        description=form_data.get('description', '')
    )
    
    # Parse tax amount
    tax_percentage = None
    if form_data.get('gst'):
        try:
            tax_percentage = Decimal(str(form_data.get('gst')))
        except (ValueError, TypeError):
            tax_percentage = None
    
    payment_term = None
    if form_data.get('termType'):
        payment_term = PaymentTerm(
            term_type=form_data.get('termType'),
            due_date=form_data.get('dueDate') or None
        )

    return Invoice(
        invoice_number=form_data.get('invoiceNumber', ''),
        issue_date=form_data.get('issueDate', ''),
        supplier=supplier,
        customer=customer,
        items=[item],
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
        'description': invoice.items[0].name if invoice.items else '',
        'quantity': invoice.items[0].quantity if invoice.items else 0,
        'unit_price': float(invoice.items[0].unit_cost) if invoice.items else 0,
        'subtotal': float(invoice.subtotal),
        'gst': float(invoice.tax_percentage or 0),
        'total': float(invoice.total_amount),
        'payment_term': {
            'term_type': invoice.payment_term.term_type,
            'due_date': invoice.payment_term.due_date
        } if invoice.payment_term else None,
        'notes': invoice.notes or '',
        'terms': invoice.terms or ''
    }