from rest_framework import serializers
from .models import BillExtraction


class BillExtractionSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    pdf_url = serializers.SerializerMethodField()
    
    class Meta:
        model = BillExtraction
        fields = [
            'id', 'original_filename', 'company_name', 'customer_name',
            'invoice_number', 'invoice_date', 'due_date', 'total_amount',
            'currency', 'extraction_confidence', 'created_at', 'updated_at',
            'image_url', 'pdf_url', 'pdf_generated_at'
        ]
    
    def get_image_url(self, obj):
        if obj.image:
            return obj.image.url
        return None
    
    def get_pdf_url(self, obj):
        if obj.generated_pdf:
            return obj.generated_pdf.url
        return None