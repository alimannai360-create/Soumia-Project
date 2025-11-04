from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.platypus.flowables import HRFlowable
from datetime import datetime
import os
from django.conf import settings


class InvoicePDFGenerator:
    """Generate professional PDF invoices from extracted bill data"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for the invoice"""
        # Company name style
        self.styles.add(ParagraphStyle(
            name='CompanyName',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            alignment=0  # Left align
        ))
        
        # Invoice title style
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#e74c3c'),
            spaceAfter=12,
            alignment=2  # Right align
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=6,
            spaceBefore=12
        ))
        
        # Address style
        self.styles.add(ParagraphStyle(
            name='Address',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=3
        ))
        
        # Total style
        self.styles.add(ParagraphStyle(
            name='Total',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            alignment=2,  # Right align
            fontName='Helvetica-Bold'
        ))
    
    def generate_invoice_pdf(self, bill_data, output_path):
        """
        Generate a professional PDF invoice from extracted bill data
        
        Args:
            bill_data: Dictionary containing extracted bill information
            output_path: Path where the PDF should be saved
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create the PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build the story (content)
            story = []
            
            # Header section
            story.extend(self._build_header(bill_data))
            
            # Company and customer info
            story.extend(self._build_company_customer_info(bill_data))
            
            # Invoice details
            story.extend(self._build_invoice_details(bill_data))
            
            # Line items table
            story.extend(self._build_line_items_table(bill_data))
            
            # Totals section
            story.extend(self._build_totals_section(bill_data))
            
            # Footer
            story.extend(self._build_footer(bill_data))
            
            # Build the PDF
            doc.build(story)
            
            return True
            
        except Exception as e:
            return False
    
    def _build_header(self, bill_data):
        """Build the header section"""
        story = []
        
        # Create a table for header layout
        company_name = "Sou's Marketplace"  # Always use this company name
        invoice_title = "FACTURE"
        
        header_data = [
            [
                Paragraph(company_name, self.styles['CompanyName']),
                Paragraph(invoice_title, self.styles['InvoiceTitle'])
            ]
        ]
        
        header_table = Table(header_data, colWidths=[4*inch, 2.5*inch])
        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(header_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_company_customer_info(self, bill_data):
        """Build company and customer information section"""
        story = []
        
        customer = bill_data.get('customer', {})
        
        # Company info - Always use Sou's Marketplace details
        company_info = [
            "Sou's Marketplace",
            "123 Rue du Commerce",
            "Paris, France 75001",
            "Téléphone: +33 1 23 45 67 89",
            "Email: info@sousmarketplace.com"
        ]
        
        # Customer info
        customer_info = []
        customer_info.append("FACTURER À :")
        if customer.get('name'):
            customer_info.append(customer['name'])
        if customer.get('address'):
            customer_info.append(customer['address'])
        if customer.get('phone'):
            customer_info.append(f"Phone: {customer['phone']}")
        if customer.get('email'):
            customer_info.append(f"Email: {customer['email']}")
        
        # Create table for company and customer info
        info_data = [
            [
                Paragraph('<br/>'.join(company_info), self.styles['Address']),
                Paragraph('<br/>'.join(customer_info), self.styles['Address'])
            ]
        ]
        
        info_table = Table(info_data, colWidths=[3*inch, 3*inch])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_invoice_details(self, bill_data):
        """Build invoice details section"""
        story = []
        
        invoice = bill_data.get('invoice', {})
        
        details_data = [
            ['Invoice Number:', invoice.get('number', 'N/A')],
            ['Invoice Date:', invoice.get('date', 'N/A')],
            ['Due Date:', invoice.get('due_date', 'N/A')],
        ]
        
        details_table = Table(details_data, colWidths=[2*inch, 2*inch])
        details_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(details_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_line_items_table(self, bill_data):
        """Build the line items table"""
        story = []
        
        line_items = bill_data.get('line_items', [])
        
        if not line_items:
            # Create a sample line item if none exist
            line_items = [{
                'description': 'Service/Product',
                'quantity': 1,
                'unit_price': bill_data.get('financial', {}).get('total', 0),
                'total': bill_data.get('financial', {}).get('total', 0)
            }]
        
        # Table headers
        table_data = [
            ['Description', 'Quantity', 'Unit Price', 'Total']
        ]
        
        # Add line items
        currency = bill_data.get('financial', {}).get('currency', 'USD')
        for item in line_items:
            table_data.append([
                item.get('description', ''),
                str(item.get('quantity', 1)),
                f"{currency} {item.get('unit_price', 0):.2f}",
                f"{currency} {item.get('total', 0):.2f}"
            ])
        
        # Create the table
        items_table = Table(table_data, colWidths=[3*inch, 1*inch, 1.25*inch, 1.25*inch])
        items_table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.beige, colors.white]),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(items_table)
        story.append(Spacer(1, 20))
        
        return story
    
    def _build_totals_section(self, bill_data):
        """Build the totals section"""
        story = []
        
        financial = bill_data.get('financial', {})
        currency = financial.get('currency', 'USD')
        
        # Totals data
        totals_data = []
        
        if financial.get('subtotal'):
            totals_data.append(['Subtotal:', f"{currency} {financial['subtotal']:.2f}"])
        
        if financial.get('tax_rate') and financial.get('tax_amount'):
            tax_label = f"Tax ({financial['tax_rate']:.1f}%):"
            totals_data.append([tax_label, f"{currency} {financial['tax_amount']:.2f}"])
        
        # Total amount
        total_amount = financial.get('total', 0)
        totals_data.append(['TOTAL:', f"{currency} {total_amount:.2f}"])
        
        # Create totals table (right-aligned)
        totals_table = Table(totals_data, colWidths=[1.5*inch, 1.5*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -2), 10),
            ('FONTSIZE', (0, -1), (-1, -1), 14),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor('#e74c3c')),
            ('LINEBELOW', (0, -1), (-1, -1), 2, colors.HexColor('#e74c3c')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        # Right-align the totals table
        totals_wrapper = Table([[totals_table]], colWidths=[6.5*inch])
        totals_wrapper.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
        ]))
        
        story.append(totals_wrapper)
        story.append(Spacer(1, 30))
        
        return story
    
    def _build_footer(self, bill_data):
        """Build the footer section"""
        story = []
        
        # Add a horizontal line
        story.append(HRFlowable(width="100%", thickness=1, lineCap='round', color=colors.grey))
        story.append(Spacer(1, 10))
        
        # Footer text
        footer_text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"
        story.append(Paragraph(footer_text, self.styles['Address']))
        
        return story