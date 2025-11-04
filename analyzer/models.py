from django.db import models
from django.contrib.auth.models import User
import uuid


class BillExtraction(models.Model):
    """Model to store extracted bill data and generated PDFs"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Original image
    image = models.ImageField(upload_to='bills/')
    original_filename = models.CharField(max_length=255)
    
    # Extracted data
    company_name = models.CharField(max_length=255, blank=True)
    company_address = models.TextField(blank=True)
    company_phone = models.CharField(max_length=50, blank=True)
    company_email = models.EmailField(blank=True)
    
    # Customer info
    customer_name = models.CharField(max_length=255, blank=True)
    customer_address = models.TextField(blank=True)
    customer_phone = models.CharField(max_length=50, blank=True)
    customer_email = models.EmailField(blank=True)
    
    # Invoice details
    invoice_number = models.CharField(max_length=100, blank=True)
    invoice_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    
    # Financial info
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=10, default='USD')
    
    # Items/Services (JSON field for line items)
    line_items = models.JSONField(default=list, blank=True)
    
    # Processing info
    extraction_confidence = models.FloatField(null=True, blank=True)
    gemini_response = models.TextField(blank=True)
    
    # Generated PDF
    generated_pdf = models.FileField(upload_to='generated_invoices/', null=True, blank=True)
    pdf_generated_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Unique identifier for PDF filename
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Bill Extraction - {self.original_filename} - {self.company_name or 'Unknown Company'}"
    
    @property
    def pdf_filename(self):
        """Generate a clean PDF filename"""
        company = self.company_name or 'Invoice'
        invoice_num = self.invoice_number or str(self.uuid)[:8]
        return f"{company}_{invoice_num}.pdf".replace(' ', '_')