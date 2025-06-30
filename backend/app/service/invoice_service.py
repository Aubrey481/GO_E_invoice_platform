import requests
import os
from typing import Dict
from pydantic import ValidationError
from app.models.invoice_model import Invoice
from app.utils.invoice_utils import create_invoice_from_form_data, invoice_to_api_payload


class InvoiceService:
    """Service for generating invoices using invoice-generator.com API"""
    
    BASE_URL = os.getenv("INVOICE_GENERATOR_BASE_URL", "https://invoice-generator.com")
    API_KEY = os.getenv("INVOICE_GENERATOR_API_KEY")
    
    @classmethod
    def generate_invoice(cls, invoice: Invoice, format_type: str = "pdf") -> bytes:
        """
        Generate invoice in specified format
        
        Args:
            invoice: Invoice model instance
            format_type: "pdf" or "xml"
            
        Returns:
            bytes: Generated invoice file content
        """
        if not cls.API_KEY:
            raise ValueError("INVOICE_GENERATOR_API_KEY environment variable is required")
        
        # Pydantic models are automatically validated, so we don't need explicit validation
        payload = invoice_to_api_payload(invoice, format_type)
        headers = cls._build_headers(format_type)
        
        # Use different endpoint for XML/UBL format
        url = f"{cls.BASE_URL}/ubl" if format_type == "xml" else cls.BASE_URL
        
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            return response.content
        else:
            raise Exception(f"Invoice generation failed: {response.status_code} - {response.text}")
    
    @classmethod
    def generate_from_form_data(cls, form_data: Dict, format_type: str = "pdf") -> bytes:
        """
        Generate invoice from form data (convenience method)
        
        Args:
            form_data: Raw form data dictionary
            format_type: "pdf" or "xml"
            
        Returns:
            bytes: Generated invoice file content
        
        Raises:
            ValidationError: If form data is invalid
            ValueError: If API key is missing
            Exception: If invoice generation fails
        """
        try:
            invoice = create_invoice_from_form_data(form_data)
            return cls.generate_invoice(invoice, format_type)
        except ValidationError as e:
            raise ValueError(f"Invalid invoice data: {str(e)}")
    
    @classmethod
    def _build_headers(cls, format_type: str) -> Dict[str, str]:
        """Build request headers"""
        headers = {
            "Authorization": f"Bearer {cls.API_KEY}",
            "Content-Type": "application/json"
        }
        
        # XML/UBL endpoint doesn't need special Accept header
        return headers