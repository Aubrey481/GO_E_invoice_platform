from typing import Dict
from decimal import Decimal
from app.models.invoice_model import Invoice, InvoiceItem, InvoiceParty


def format_party_address(party: InvoiceParty) -> str:
    """Format party information for invoice display"""
    parts = []
    if party.name:
        parts.append(party.name)
    if party.abn:
        parts.append(party.abn)
    if party.contact_info:
        parts.append(party.contact_info)
    if party.address:
        parts.append(party.address)
    
    return '\n'.join(parts) if parts else party.name or ''


def create_invoice_from_form_data(form_data: Dict) -> Invoice:
    """Create Invoice from form data"""
    supplier = InvoiceParty(
        name=form_data.get('supplierName', ''),
        abn=form_data.get('abn', '') or None,
        contact_info=form_data.get('contactInfo', '') or None
    )
    
    customer = InvoiceParty(
        name=form_data.get('customerName', ''),
        contact_info=form_data.get('customerContact', '') or None
    )
    
    # Create single item from form data
    item = InvoiceItem(
        name=form_data.get('description', ''),
        quantity=int(form_data.get('quantity', 1)),
        unit_cost=Decimal(str(form_data.get('unitPrice', '0')))
    )
    
    # Parse tax amount
    tax_amount = None
    if form_data.get('gst'):
        try:
            tax_amount = Decimal(str(form_data.get('gst')))
        except (ValueError, TypeError):
            tax_amount = None
    
    return Invoice(
        invoice_number=form_data.get('invoiceNumber', ''),
        issue_date=form_data.get('issueDate', ''),
        supplier=supplier,
        customer=customer,
        items=[item],
        title=form_data.get('invoiceTitle') or None,
        tax_amount=tax_amount
    )


def invoice_to_api_payload(invoice: Invoice, format_type: str = "pdf") -> Dict:
    """Convert Invoice to invoice-generator.com API payload"""
    payload = {
        "from": format_party_address(invoice.supplier),
        "to": format_party_address(invoice.customer),
        "number": invoice.invoice_number,
        "date": invoice.issue_date,
        "currency": invoice.currency,
        "items": [
            {
                "name": item.name,
                "quantity": item.quantity,
                "unit_cost": float(item.unit_cost)
            }
            for item in invoice.items
        ]
    }
    
    # Add optional fields
    if invoice.title:
        payload["notes"] = invoice.title
    
    if invoice.due_date:
        payload["due_date"] = invoice.due_date
    
    if invoice.tax_amount:
        payload["tax"] = float(invoice.tax_amount)
    
    if invoice.terms:
        payload["terms"] = invoice.terms
    
    # Note: invoice-generator.com uses Accept header for format, not payload parameter
    
    return payload


def create_preview_data(invoice: Invoice) -> Dict:
    """Create preview data from Invoice"""
    return {
        'invoice_number': invoice.invoice_number,
        'supplier': invoice.supplier.name,
        'customer': invoice.customer.name,
        'description': invoice.items[0].name if invoice.items else '',
        'quantity': invoice.items[0].quantity if invoice.items else 0,
        'unit_price': float(invoice.items[0].unit_cost) if invoice.items else 0,
        'subtotal': float(invoice.subtotal),
        'gst': float(invoice.tax_amount or 0),
        'total': float(invoice.total_amount)
    }