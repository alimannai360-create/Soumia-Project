from django.contrib import admin
from .models import BillExtraction


@admin.register(BillExtraction)
class BillExtractionAdmin(admin.ModelAdmin):
    list_display = [
        'original_filename', 'company_name', 'customer_name', 
        'invoice_number', 'total_amount', 'currency', 'created_at'
    ]
    list_filter = ['currency', 'created_at', 'pdf_generated_at']
    search_fields = ['original_filename', 'company_name', 'customer_name', 'invoice_number']
    readonly_fields = ['created_at', 'updated_at', 'uuid']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'original_filename', 'image', 'uuid')
        }),
        ('Company Information', {
            'fields': ('company_name', 'company_address', 'company_phone', 'company_email')
        }),
        ('Customer Information', {
            'fields': ('customer_name', 'customer_address', 'customer_phone', 'customer_email')
        }),
        ('Invoice Details', {
            'fields': ('invoice_number', 'invoice_date', 'due_date')
        }),
        ('Financial Information', {
            'fields': ('currency', 'subtotal', 'tax_rate', 'tax_amount', 'total_amount')
        }),
        ('Line Items', {
            'fields': ('line_items',),
            'classes': ('collapse',)
        }),
        ('Generated PDF', {
            'fields': ('generated_pdf', 'pdf_generated_at')
        }),
        ('Technical Details', {
            'fields': ('extraction_confidence', 'gemini_response'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )