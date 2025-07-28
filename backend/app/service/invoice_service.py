import requests
import os
import json
from typing import Dict
from pydantic import ValidationError
from app.models.invoice_model import Invoice
from app.utils.invoice_utils import create_invoice_from_form_data
import time
import base64
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO

class PayPalAPI:
    BASE_URL = "https://api-m.sandbox.paypal.com"  # use live URL in production
    # get access token
    @classmethod
    def get_access_token(cls) -> str:
        client_id = os.getenv("PAYPAL_CLIENT_ID")
        client_secret = os.getenv("PAYPAL_CLIENT_SECRET")

        if not client_id or not client_secret:
            raise Exception("Missing PayPal client credentials")

        auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()

        headers = {
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        }

        data = {"grant_type": "client_credentials"}

        print("=== Requesting PayPal Access Token ===")
        print("URL:", f"{cls.BASE_URL}/v1/oauth2/token")
        print("Method: POST")
        print("Headers:", headers)
        print("Request Body:", data)

        response = requests.post(
            f"{cls.BASE_URL}/v1/oauth2/token",
            headers=headers,
            data=data
        )
        
        print("=== PayPal Access Token Response ===")
        print("Status Code:", response.status_code)
        print("Response Headers:", dict(response.headers))
        print("Response Body:", response.text)
        if response.status_code != 200:
            raise Exception("Failed to obtain PayPal access token")

        return response.json()["access_token"]

    @classmethod
    def get_invoice_details(cls, invoice_id: str) -> Dict:
        """Get invoice details from PayPal"""
        access_token = cls.get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        print("=== Getting Invoice Details from PayPal ===")
        print("URL:", f"{cls.BASE_URL}/v2/invoicing/invoices/{invoice_id}")
        print("Method: GET")
        print("Headers:", headers)

        response = requests.get(
            f"{cls.BASE_URL}/v2/invoicing/invoices/{invoice_id}",
            headers=headers
        )

        try:
            response_data = response.json()
        except Exception:
            print("Failed to parse PayPal response JSON.")
            raise
        
        print("=== PayPal Get Invoice Details Response ===")
        print("Status Code:", response.status_code)
        print("Response Headers:", dict(response.headers))
        print("Response Body (JSON):")
        print(json.dumps(response_data, indent=2))

        if response.status_code != 200:
            raise Exception(f"Failed to get invoice details: {response.status_code} - {response.text}")

        return response_data

    # @classmethod
    # def list_invoices(cls, page_size: int = 20, page: int = 1, total_count_required: bool = True) -> Dict:
    #     """List invoices from PayPal"""
    #     access_token = cls.get_access_token()
    #     headers = {
    #         "Authorization": f"Bearer {access_token}",
    #         "Content-Type": "application/json",
    #     }

    #     params = {
    #         "page_size": page_size,
    #         "page": page,
    #         "total_count_required": str(total_count_required).lower()
    #     }

    #     response = requests.get(
    #         f"{cls.BASE_URL}/v2/invoicing/invoices",
    #         headers=headers,
    #         params=params
    #     )

    #     if response.status_code != 200:
    #         raise Exception(f"Failed to list invoices: {response.status_code} - {response.text}")

    #     return response.json()

    @classmethod
    def get_invoice_status(cls, invoice_id: str) -> str:
        """Get invoice status from PayPal"""
        try:
            invoice_details = cls.get_invoice_details(invoice_id)
            return invoice_details.get("status", "UNKNOWN")
        except Exception as e:
            print(f"Error getting status for invoice {invoice_id}: {e}")
            return "UNKNOWN"

    @classmethod
    def send_invoice(cls, invoice_id: str, send_to_recipient: bool = True, send_to_invoicer: bool = False) -> Dict:
        """Send invoice to recipients via PayPal"""
        access_token = cls.get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        payload = {
            "send_to_recipient": send_to_recipient,
            "send_to_invoicer": send_to_invoicer
        }

        print(f"=== Sending Invoice {invoice_id} to Recipients ===")
        print("URL:", f"{cls.BASE_URL}/v2/invoicing/invoices/{invoice_id}/send")
        print("Method: POST")
        print("Headers:", headers)
        print("Request Body (JSON):")
        print(json.dumps(payload, indent=2))

        response = requests.post(
            f"{cls.BASE_URL}/v2/invoicing/invoices/{invoice_id}/send",
            headers=headers,
            json=payload
        )

        try:
            response_data = response.json()
        except Exception:
            print("Failed to parse PayPal response JSON.")
            raise
        
        print("=== PayPal Send Invoice Response ===")
        print("Status Code:", response.status_code)
        print("Response Headers:", dict(response.headers))
        print("Response Body (JSON):")
        print(json.dumps(response_data, indent=2))

        if response.status_code not in [200, 202]:
            raise Exception(f"Failed to send invoice: {response.status_code} - {response.text}")

        return {
            "success": True,
            "message": "Invoice sent successfully",
            "invoice_id": invoice_id
        }

    @classmethod
    def download_invoice_pdf(cls, invoice_id: str) -> bytes:
        """Download an existing invoice PDF from PayPal (not used - we generate locally)"""
        # This method is not used since we generate PDFs locally
        # Keeping for potential future use
        pass

    @classmethod
    def download_invoice_xml(cls, invoice_id: str) -> bytes:
        """Download an existing invoice XML from PayPal (not used - we generate locally)"""
        # This method is not used since we generate XMLs locally
        # Keeping for potential future use
        pass

class InvoiceService:
    @classmethod
    def generate_invoice(cls, invoice: Invoice, format_type: str = "pdf") -> bytes:
        access_token = PayPalAPI.get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            'Prefer': 'return=representation',
        }
        pdf_headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/pdf"
        }


        payload = cls._to_paypal_invoice_payload(invoice)

        print("=== Sending Invoice Creation Request to PayPal ===")
        print("URL:", f"{PayPalAPI.BASE_URL}/v2/invoicing/invoices")
        print("Method: POST")
        print("Headers:", headers)
        print("Request Body (JSON):")
        print(json.dumps(payload, indent=2))

        response = requests.post(
            f"{PayPalAPI.BASE_URL}/v2/invoicing/invoices",
            headers=headers,
            json=payload
        )
      
        try:
            response_data = response.json()
        except Exception:
            print("Failed to parse PayPal response JSON.")
            raise
        
        print("=== PayPal API Response ===")
        print("Status Code:", response.status_code)
        print("Response Headers:", dict(response.headers))
        print("Response Body (JSON):")
        print(json.dumps(response_data, indent=2))

        if response.status_code != 201:
            raise Exception(f"PayPal invoice creation failed: {response.status_code} - {response.text}")
       
        invoice_id = response_data.get("id")
        print("id", invoice_id)
        if not invoice_id:
            raise Exception(f"Missing 'id' in response: {response_data}")
       
        # Invoice is created and saved automatically without calling send endpoint
        # Download PDF
        time.sleep(1)

        # Get invoice details to include PayPal view link
        print("=== Getting Invoice Details for View URL ===")
        print("URL:", f"{PayPalAPI.BASE_URL}/v2/invoicing/invoices/{invoice_id}")
        print("Method: GET")
        print("Headers:", headers)
        
        invoice_details_response = requests.get(
            f"{PayPalAPI.BASE_URL}/v2/invoicing/invoices/{invoice_id}",
            headers=headers
        )
        
        try:
            invoice_details = invoice_details_response.json()
        except Exception:
            print("Failed to retrieve invoice details for view URL.")
            view_url = None
        else:
            print("=== PayPal Invoice Details Response ===")
            print("Status Code:", invoice_details_response.status_code)
            print("Response Headers:", dict(invoice_details_response.headers))
            print("Response Body (JSON):")
            print(json.dumps(invoice_details, indent=2))
            view_url = invoice_details.get("detail", {}).get("metadata", {}).get("invoicer_view_url")

        # Generate content based on format type
        if format_type.lower() == "xml":
            xml_content = cls._generate_xml_invoice(invoice, invoice_id, view_url)
            return xml_content
        else:
            # Default to PDF
            pdf_content = cls._generate_pdf_invoice(invoice, invoice_id, view_url)
            return pdf_content

    @classmethod
    def _generate_pdf_invoice(cls, invoice: Invoice, invoice_id: str, view_url: str | None) -> bytes:
        """Generate PDF invoice using reportlab"""
        print("[InvoiceService] Generating PDF with invoice data:")
        print(f"  Invoice Number: {invoice.invoice_number}")
        print(f"  Issue Date: {invoice.issue_date}")
        print(f"  Supplier: {invoice.supplier.given_name} {invoice.supplier.surname}, Email: {invoice.supplier.email}, ABN: {invoice.supplier.abn}, Contact: {invoice.supplier.contact_info}")
        print(f"  Customer: {invoice.customer.given_name} {invoice.customer.surname}, Email: {invoice.customer.email}, ABN: {invoice.customer.abn}, Contact: {invoice.customer.contact_info}")
        print(f"  Items:")
        for item in invoice.items:
            print(f"    - {item.name}: Qty={item.quantity}, UnitCost={item.unit_cost}, Total={item.total_cost}, Desc={item.description}")
        print(f"  Subtotal: {invoice.subtotal}")
        print(f"  Tax %: {invoice.tax_percentage}")
        print(f"  Total: {invoice.total_amount}")
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        title = Paragraph(f"INVOICE #{invoice.invoice_number}", title_style)
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Invoice details table
        invoice_data = [
            ['Invoice Number:', invoice.invoice_number],
            ['Issue Date:', invoice.issue_date],
            ['Invoice ID:', invoice_id]
        ]
        
        if invoice.currency:
            invoice_data.append(['Currency:', invoice.currency])
        
        invoice_table = Table(invoice_data, colWidths=[2*inch, 4*inch])
        invoice_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(invoice_table)
        story.append(Spacer(1, 20))
        
        # Supplier and Customer information (without ABN and Contact)
        party_data = [
            ['Supplier:', f"{invoice.supplier.given_name} {invoice.supplier.surname}"],
            ['', f"Email: {invoice.supplier.email or 'N/A'}"],
            ['', ''],  # Empty row for spacing
            ['Customer:', f"{invoice.customer.given_name} {invoice.customer.surname}"],
            ['', f"Email: {invoice.customer.email or 'N/A'}"]
        ]
        
        party_table = Table(party_data, colWidths=[1.5*inch, 4.5*inch])
        party_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(party_table)
        story.append(Spacer(1, 30))
        
        # Items table
        items_data = [['Description', 'Quantity', 'Unit Cost', 'Total']]
        for item in invoice.items:
            items_data.append([
                item.name,
                str(item.quantity),
                f"${item.unit_cost:.2f}",
                f"${item.total_cost:.2f}"
            ])
        
        items_table = Table(items_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),  # Right align numbers
        ]))
        story.append(items_table)
        story.append(Spacer(1, 20))
        
        # Totals
        totals_data = [
            ['Subtotal:', f"${invoice.subtotal:.2f}"],
        ]
        
        if invoice.tax_percentage is not None:
            tax_amount = invoice.subtotal * invoice.tax_percentage / 100
            totals_data.append(['Tax:', f"${tax_amount:.2f}"])
        
        totals_data.append(['Total:', f"${invoice.total_amount:.2f}"])
        
        totals_table = Table(totals_data, colWidths=[4*inch, 2*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, -1), (1, -1), 'Helvetica-Bold'),  # Make total bold
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(totals_table)
        story.append(Spacer(1, 30))
        
        # Notes and Terms
        if invoice.notes:
            notes_style = ParagraphStyle(
                'Notes',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=12
            )
            notes = Paragraph(f"<b>Notes:</b> {invoice.notes}", notes_style)
            story.append(notes)
        
        if invoice.terms:
            terms_style = ParagraphStyle(
                'Terms',
                parent=styles['Normal'],
                fontSize=10
            )
            terms = Paragraph(f"<b>Terms:</b> {invoice.terms}", terms_style)
            story.append(terms)
        
        # Add PayPal information section
        story.append(Spacer(1, 20))
        
        paypal_info_style = ParagraphStyle(
            'PayPalInfo',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=1  # Center alignment
        )
        
        paypal_info = Paragraph(f"<b>PayPal Invoice ID:</b> {invoice_id}", paypal_info_style)
        story.append(paypal_info)
        
        # Add PayPal view link if available
        if view_url:
            view_link_style = ParagraphStyle(
                'ViewLink',
                parent=styles['Normal'],
                fontSize=11,
                color=colors.blue,
                alignment=1,  # Center alignment
                spaceAfter=6
            )
            view_link = Paragraph(f"<b>View Online:</b> <a href='{view_url}'>{view_url}</a>", view_link_style)
            story.append(view_link)
            
            # Add a note about the link
            note_style = ParagraphStyle(
                'Note',
                parent=styles['Normal'],
                fontSize=9,
                color=colors.grey,
                alignment=1  # Center alignment
            )
            note = Paragraph("Click the link above to view this invoice in PayPal", note_style)
            story.append(note)
        
        # Build PDF
        doc.build(story)
        pdf_content = buffer.getvalue()
        buffer.close()
        
        return pdf_content

    @classmethod
    def _generate_xml_invoice(cls, invoice: Invoice, invoice_id: str, view_url: str | None) -> bytes:
        print("[InvoiceService] Generating XML with invoice data:")
        print(f"  Invoice Number: {invoice.invoice_number}")
        print(f"  Issue Date: {invoice.issue_date}")
        print(f"  Supplier: {invoice.supplier.given_name} {invoice.supplier.surname}, Email: {invoice.supplier.email}, ABN: {invoice.supplier.abn}, Contact: {invoice.supplier.contact_info}")
        print(f"  Customer: {invoice.customer.given_name} {invoice.customer.surname}, Email: {invoice.customer.email}, ABN: {invoice.customer.abn}, Contact: {invoice.customer.contact_info}")
        print(f"  Items:")
        for item in invoice.items:
            print(f"    - {item.name}: Qty={item.quantity}, UnitCost={item.unit_cost}, Total={item.total_cost}, Desc={item.description}")
        print(f"  Subtotal: {invoice.subtotal}")
        print(f"  Tax %: {invoice.tax_percentage}")
        print(f"  Total: {invoice.total_amount}")
        from xml.etree.ElementTree import Element, SubElement, tostring
        from xml.dom import minidom
        
        # Create root element
        root = Element("Invoice")
        root.set("xmlns", "http://www.example.com/invoice")
        root.set("version", "1.0")
        
        # Invoice header
        header = SubElement(root, "Header")
        SubElement(header, "InvoiceNumber").text = invoice.invoice_number
        SubElement(header, "IssueDate").text = invoice.issue_date
        SubElement(header, "Currency").text = invoice.currency
        SubElement(header, "PayPalInvoiceId").text = invoice_id
        
        if view_url:
            SubElement(header, "PayPalViewUrl").text = view_url
        
        # Supplier information
        supplier = SubElement(root, "Supplier")
        SubElement(supplier, "Name").text = f"{invoice.supplier.given_name} {invoice.supplier.surname}"
        if invoice.supplier.email:
            SubElement(supplier, "Email").text = invoice.supplier.email
        if invoice.supplier.abn:
            SubElement(supplier, "ABN").text = invoice.supplier.abn
        if invoice.supplier.contact_info:
            SubElement(supplier, "ContactInfo").text = invoice.supplier.contact_info
        
        # Customer information
        customer = SubElement(root, "Customer")
        SubElement(customer, "Name").text = f"{invoice.customer.given_name} {invoice.customer.surname}"
        if invoice.customer.email:
            SubElement(customer, "Email").text = invoice.customer.email
        if invoice.customer.abn:
            SubElement(customer, "ABN").text = invoice.customer.abn
        if invoice.customer.contact_info:
            SubElement(customer, "ContactInfo").text = invoice.customer.contact_info
        
        # Items
        items = SubElement(root, "Items")
        for item in invoice.items:
            item_elem = SubElement(items, "Item")
            SubElement(item_elem, "Name").text = item.name
            SubElement(item_elem, "Quantity").text = str(item.quantity)
            SubElement(item_elem, "UnitCost").text = str(item.unit_cost)
            SubElement(item_elem, "TotalCost").text = str(item.total_cost)
            if item.description:
                SubElement(item_elem, "Description").text = item.description
        
        # Totals
        totals = SubElement(root, "Totals")
        SubElement(totals, "Subtotal").text = str(invoice.subtotal)
        
        if invoice.tax_percentage is not None:
            tax_amount = invoice.subtotal * invoice.tax_percentage / 100
            tax_elem = SubElement(totals, "Tax")
            SubElement(tax_elem, "Percentage").text = str(invoice.tax_percentage)
            SubElement(tax_elem, "Amount").text = str(tax_amount)
        
        SubElement(totals, "TotalAmount").text = str(invoice.total_amount)
        
        # Additional information
        if invoice.notes:
            SubElement(root, "Notes").text = invoice.notes
        
        if invoice.terms:
            SubElement(root, "Terms").text = invoice.terms
        
        if invoice.payment_term:
            payment_term = SubElement(root, "PaymentTerm")
            SubElement(payment_term, "TermType").text = invoice.payment_term.term_type
            if invoice.payment_term.due_date:
                SubElement(payment_term, "DueDate").text = invoice.payment_term.due_date
        
        # Convert to pretty XML string
        rough_string = tostring(root, 'unicode')
        reparsed = minidom.parseString(rough_string)
        xml_content = reparsed.toprettyxml(indent="  ")
        
        return xml_content.encode('utf-8')
    @classmethod
    def _to_paypal_invoice_payload(cls, invoice: Invoice) -> Dict:
        return {
            "detail": {
                "invoice_number": invoice.invoice_number,
                "currency_code": invoice.currency,
                "invoice_date": invoice.issue_date,
                "note": invoice.notes or "",
                "term": invoice.terms or "",
                "payment_term": {
                    "term_type": invoice.payment_term.term_type,
                    "due_date": invoice.payment_term.due_date
                } if invoice.payment_term else None
            },
            "invoicer": {
                "name": {
                    "given_name": invoice.supplier.given_name or "aa",
                    "surname": invoice.supplier.surname or "bb"
                },
                # "address": {
                #     "address_line_1": invoice.supplier.address.address_line_1,
                #     "address_line_2": invoice.supplier.address.address_line_2,
                #     "admin_area_2": invoice.supplier.address.admin_area_2,
                #     "admin_area_1": invoice.supplier.address.admin_area_1,
                #     "postal_code": invoice.supplier.address.postal_code,
                #     "country_code": invoice.supplier.address.country_code
                # } if invoice.supplier.address else None,
                "email_address": invoice.supplier.email or "test@163.com"
            },
            "primary_recipients": [
                {
                    "billing_info": {
                        "name": {
                            "given_name": invoice.customer.given_name or "aa",
                            "surname": invoice.customer.surname or "bb"
                        },
                    #     "address": {
                    #     "address_line_1": invoice.customer.address.address_line_1,
                    #     "address_line_2": invoice.customer.address.address_line_2,
                    #     "admin_area_2": invoice.customer.address.admin_area_2,
                    #     "admin_area_1": invoice.customer.address.admin_area_1,
                    #     "postal_code": invoice.customer.address.postal_code,
                    #     "country_code": invoice.customer.address.country_code
                    # } if invoice.customer.address else None,
                        "email_address": invoice.customer.email or "test@163.com"
                    }
                }
            ],
            "items": [
                {
                    "name": item.name,
                    "quantity": str(item.quantity),
                    "unit_amount": {
                        "currency_code": invoice.currency,
                        "value": str(item.unit_cost)
                    },
                    **({
                        "tax": {
                            "name": "GST",
                            "percent": str(invoice.tax_percentage)
                        }
                    } if invoice.tax_percentage is not None else {})
                } for item in invoice.items
            ]
        }



    @classmethod
    def create_draft_invoice(cls, form_data: Dict) -> Dict:
        """
        Create a draft invoice from form data (without generating PDF/XML)
        
        Args:
            form_data: Raw form data dictionary
            
        Returns:
            Dict: Draft invoice data with PayPal invoice ID and view URL
        
        Raises:
            ValidationError: If form data is invalid
            Exception: If draft creation fails
        """
        try:
            invoice = create_invoice_from_form_data(form_data)
            return cls._create_paypal_draft(invoice)
        except ValidationError as e:
            raise ValueError(f"Invalid invoice data: {str(e)}")

    @classmethod
    def _create_paypal_draft(cls, invoice: Invoice) -> Dict:
        """Create a draft invoice in PayPal and return invoice details"""
        access_token = PayPalAPI.get_access_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            'Prefer': 'return=representation',
        }

        payload = cls._to_paypal_invoice_payload(invoice)

        print("=== Sending Draft Invoice Creation Request to PayPal ===")
        print("URL:", f"{PayPalAPI.BASE_URL}/v2/invoicing/invoices")
        print("Method: POST")
        print("Headers:", headers)
        print("Request Body (JSON):")
        print(json.dumps(payload, indent=2))

        response = requests.post(
            f"{PayPalAPI.BASE_URL}/v2/invoicing/invoices",
            headers=headers,
            json=payload
        )
      
        try:
            response_data = response.json()
        except Exception:
            print("Failed to parse PayPal response JSON.")
            raise
        
        print("=== PayPal API Response ===")
        print("Status Code:", response.status_code)
        print("Response Headers:", dict(response.headers))
        print("Response Body (JSON):")
        print(json.dumps(response_data, indent=2))

        if response.status_code != 201:
            raise Exception(f"PayPal invoice creation failed: {response.status_code} - {response.text}")
       
        invoice_id = response_data.get("id")
        print("id", invoice_id)
        if not invoice_id:
            raise Exception(f"Missing 'id' in response: {response_data}")

        # After creating the invoice, get the actual status from PayPal
        actual_status = PayPalAPI.get_invoice_status(invoice_id)

        return {
            "invoice_id": invoice_id,
            "status": actual_status.lower(),  # Use actual PayPal status
            "invoice_data": invoice.model_dump()
        }

    @classmethod
    def create_draft_invoice_with_storage(cls, form_data: Dict, db_session, user_id: int) -> Dict:
        """
        Create a draft invoice and store it in the database
        
        Args:
            form_data: Raw form data dictionary
            db_session: Database session
            user_id: ID of the user creating the invoice
        Returns:
            Dict: Draft invoice data with database storage info
        """
        try:
            # Create draft in PayPal
            draft_result = cls.create_draft_invoice(form_data)
            
            # Store in database
            from app.service.invoice_message_service import InvoiceMessageService
            invoice_message_service = InvoiceMessageService(db_session)
            
            # Get actual status from PayPal
            actual_status = PayPalAPI.get_invoice_status(draft_result["invoice_id"])

            # Store in database with actual status
            stored_invoice = invoice_message_service.create_invoice_message(
                user_id=user_id,
                paypal_invoice_id=draft_result["invoice_id"],
                invoice_number=form_data.get('invoiceNumber', ''),
                invoice_data=form_data,
                status=actual_status.upper()  # Use actual PayPal status
            )
            
            # Combine PayPal and database data
            return {
                "success": True,
                "paypal_invoice_id": draft_result["invoice_id"],
                "status": actual_status.upper(),
                "database_id": stored_invoice["id"],
                "preview_data": stored_invoice["preview_data"]
            }
            
        except Exception as e:
            raise ValueError(f"Failed to create draft invoice: {str(e)}")

    @classmethod
    def export_from_form_data(cls, form_data: Dict, format_type: str = "pdf") -> bytes:
        """
        Export invoice from form data to PDF or XML format
        Always generate locally. If paypal_invoice_id is present, fetch the PayPal view link and include it.
        """
        paypal_invoice_id = form_data.get("paypal_invoice_id")
        view_url = None
        if paypal_invoice_id:
            try:
                details = PayPalAPI.get_invoice_details(paypal_invoice_id)
                view_url = details.get("detail", {}).get("metadata", {}).get("invoicer_view_url")
            except Exception as e:
                print(f"[InvoiceService] Warning: Could not fetch PayPal view link: {e}")
                view_url = None
        try:
            invoice = create_invoice_from_form_data(form_data)
            if format_type.lower() == "xml":
                return cls._generate_xml_invoice(invoice, paypal_invoice_id or "", view_url)
            else:
                return cls._generate_pdf_invoice(invoice, paypal_invoice_id or "", view_url)
        except ValidationError as e:
            raise ValueError(f"Invalid invoice data: {str(e)}")

    @classmethod
    def send_invoice(cls, paypal_invoice_id: str, send_to_recipient: bool = True, send_to_invoicer: bool = False) -> Dict:
        """
        Send invoice to recipients via PayPal API
        
        Args:
            paypal_invoice_id: PayPal invoice ID
            send_to_recipient: Whether to send to the recipient (customer)
            send_to_invoicer: Whether to send to the invoicer (supplier)
            
        Returns:
            Dict: Send result with success status and message
        """
        try:
            # Send invoice via PayPal API
            send_result = PayPalAPI.send_invoice(paypal_invoice_id, send_to_recipient, send_to_invoicer)
            
            # After successful send, the status should be SENT
            # Get updated status from PayPal to confirm
            updated_status = PayPalAPI.get_invoice_status(paypal_invoice_id)
            
            # If PayPal doesn't return SENT, we'll use SENT anyway since the send was successful
            if updated_status.upper() != "SENT":
                print(f"Warning: PayPal returned status '{updated_status}' after send, but using 'SENT'")
                updated_status = "SENT"
            
            return {
                "success": True,
                "message": "Invoice sent successfully",
                "invoice_id": paypal_invoice_id,
                "status": updated_status,
                "send_to_recipient": send_to_recipient,
                "send_to_invoicer": send_to_invoicer
            }
            
        except Exception as e:
            raise ValueError(f"Failed to send invoice: {str(e)}")
    
    # @classmethod
    # def _build_headers(cls, format_type: str) -> Dict[str, str]:
    #     """Build request headers"""
    #     headers = {
    #         "Authorization": f"Bearer {cls.API_KEY}",
    #         "Content-Type": "application/json"
    #     }
        
    #     # XML/UBL endpoint doesn't need special Accept header
    #     return headers