from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import json
import os
from datetime import datetime
from decimal import Decimal

from .models import BillExtraction
from .services import GeminiBillExtractor
from .pdf_generator import InvoicePDFGenerator
from .serializers import BillExtractionSerializer


def home(request):
    """Home page with upload form"""
    recent_extractions = BillExtraction.objects.all()[:10]
    return render(request, 'analyzer/home.html', {
        'recent_extractions': recent_extractions
    })


@api_view(['POST'])
def extract_bill_data(request):
    """API endpoint to extract data from bill image"""
    if 'image' not in request.FILES:
        return Response({
            'error': 'Aucun fichier image fourni'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    image_file = request.FILES['image']
    
    # Validate file type
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif']
    if image_file.content_type not in allowed_types:
        return Response({
            'error': 'Type de fichier invalide. Veuillez télécharger une image JPEG, PNG ou GIF.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Create BillExtraction instance
        extraction = BillExtraction.objects.create(
            image=image_file,
            original_filename=image_file.name,
            user=request.user if request.user.is_authenticated else None
        )
        
        # Extract data using Gemini
        extractor = GeminiBillExtractor()
        result = extractor.extract_bill_data(extraction.image.path)
        
        if result.get('success'):
            # Update extraction with results
            data = result['data']
            
            # Company info
            company = data.get('company', {})
            extraction.company_name = company.get('name', '')
            extraction.company_address = company.get('address', '')
            extraction.company_phone = company.get('phone', '')
            extraction.company_email = company.get('email', '')
            
            # Customer info
            customer = data.get('customer', {})
            extraction.customer_name = customer.get('name', '')
            extraction.customer_address = customer.get('address', '')
            extraction.customer_phone = customer.get('phone', '')
            extraction.customer_email = customer.get('email', '')
            
            # Invoice details
            invoice = data.get('invoice', {})
            extraction.invoice_number = invoice.get('number', '')
            
            # Parse dates
            if invoice.get('date'):
                try:
                    extraction.invoice_date = datetime.strptime(invoice['date'], '%Y-%m-%d').date()
                except:
                    pass
            
            if invoice.get('due_date'):
                try:
                    extraction.due_date = datetime.strptime(invoice['due_date'], '%Y-%m-%d').date()
                except:
                    pass
            
            # Financial info
            financial = data.get('financial', {})
            extraction.currency = financial.get('currency', 'USD')
            
            if financial.get('subtotal'):
                extraction.subtotal = Decimal(str(financial['subtotal']))
            if financial.get('tax_amount'):
                extraction.tax_amount = Decimal(str(financial['tax_amount']))
            if financial.get('tax_rate'):
                extraction.tax_rate = Decimal(str(financial['tax_rate']))
            if financial.get('total'):
                extraction.total_amount = Decimal(str(financial['total']))
            
            # Line items
            extraction.line_items = data.get('line_items', [])
            
            # Confidence and response
            extraction.extraction_confidence = data.get('confidence', 0.0)
            extraction.gemini_response = json.dumps(result)
            
            extraction.save()
            
            # Serialize and return the result
            serializer = BillExtractionSerializer(extraction)
            return Response({
                'success': True,
                'extraction': serializer.data,
                'extracted_data': data
            }, status=status.HTTP_201_CREATED)
        
        else:
            # Save the error response
            extraction.gemini_response = json.dumps(result)
            extraction.save()
            
            return Response({
                'success': False,
                'error': result.get('message', 'Échec de l\'extraction'),
                'extraction_id': extraction.id
            }, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        return Response({
            'error': f'Échec de l\'extraction : {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def generate_pdf(request, extraction_id):
    """Generate PDF invoice from extracted data"""
    try:
        extraction = get_object_or_404(BillExtraction, id=extraction_id)
        
        # Prepare data for PDF generation
        pdf_data = {
            'company': {
                'name': extraction.company_name,
                'address': extraction.company_address,
                'phone': extraction.company_phone,
                'email': extraction.company_email,
            },
            'customer': {
                'name': extraction.customer_name,
                'address': extraction.customer_address,
                'phone': extraction.customer_phone,
                'email': extraction.customer_email,
            },
            'invoice': {
                'number': extraction.invoice_number,
                'date': extraction.invoice_date.strftime('%Y-%m-%d') if extraction.invoice_date else '',
                'due_date': extraction.due_date.strftime('%Y-%m-%d') if extraction.due_date else '',
            },
            'financial': {
                'currency': extraction.currency,
                'subtotal': float(extraction.subtotal) if extraction.subtotal else 0,
                'tax_rate': float(extraction.tax_rate) if extraction.tax_rate else 0,
                'tax_amount': float(extraction.tax_amount) if extraction.tax_amount else 0,
                'total': float(extraction.total_amount) if extraction.total_amount else 0,
            },
            'line_items': extraction.line_items or []
        }
        
        # Generate PDF
        pdf_generator = InvoicePDFGenerator()
        
        # Create PDF file path
        pdf_filename = extraction.pdf_filename
        pdf_path = os.path.join(settings.MEDIA_ROOT, 'generated_invoices', pdf_filename)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
        
        # Generate the PDF
        success = pdf_generator.generate_invoice_pdf(pdf_data, pdf_path)
        
        if success:
            # Update extraction record
            extraction.generated_pdf.name = f'generated_invoices/{pdf_filename}'
            extraction.pdf_generated_at = datetime.now()
            extraction.save()
            
            return Response({
                'success': True,
                'pdf_url': extraction.generated_pdf.url,
                'filename': pdf_filename
            })
        else:
            return Response({
                'success': False,
                'error': 'Échec de la génération du PDF'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'error': f'PDF generation failed: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def download_pdf(request, extraction_id):
    """Download generated PDF"""
    try:
        extraction = get_object_or_404(BillExtraction, id=extraction_id)
        
        if not extraction.generated_pdf:
            return Response({
                'error': 'No PDF generated for this extraction'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Return file response
        response = FileResponse(
            extraction.generated_pdf.open('rb'),
            content_type='application/pdf'
        )
        response['Content-Disposition'] = f'attachment; filename="{extraction.pdf_filename}"'
        return response
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_extraction(request, extraction_id):
    """Get a specific extraction by ID"""
    try:
        extraction = get_object_or_404(BillExtraction, id=extraction_id)
        serializer = BillExtractionSerializer(extraction)
        return Response(serializer.data)
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def list_extractions(request):
    """List all extractions with pagination"""
    extractions = BillExtraction.objects.all()
    
    # Simple pagination
    page_size = int(request.GET.get('page_size', 20))
    page = int(request.GET.get('page', 1))
    start = (page - 1) * page_size
    end = start + page_size
    
    paginated_extractions = extractions[start:end]
    serializer = BillExtractionSerializer(paginated_extractions, many=True)
    
    return Response({
        'results': serializer.data,
        'total': extractions.count(),
        'page': page,
        'page_size': page_size
    })


def extraction_detail(request, extraction_id):
    """Detailed view of a specific extraction"""
    extraction = get_object_or_404(BillExtraction, id=extraction_id)
    
    # Parse gemini response if it exists
    gemini_data = {}
    if extraction.gemini_response:
        try:
            gemini_data = json.loads(extraction.gemini_response)
        except json.JSONDecodeError:
            pass
    
    return render(request, 'analyzer/detail.html', {
        'extraction': extraction,
        'gemini_data': gemini_data
    })