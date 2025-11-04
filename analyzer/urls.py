from django.urls import path
from . import views

app_name = 'analyzer'

urlpatterns = [
    path('', views.home, name='home'),
    
    # API endpoints
    path('api/extract/', views.extract_bill_data, name='extract_bill_data'),
    path('api/extraction/<int:extraction_id>/', views.get_extraction, name='get_extraction'),
    path('api/extractions/', views.list_extractions, name='list_extractions'),
    path('api/generate-pdf/<int:extraction_id>/', views.generate_pdf, name='generate_pdf'),
    path('api/download-pdf/<int:extraction_id>/', views.download_pdf, name='download_pdf'),
    
    # Web views
    path('extraction/<int:extraction_id>/', views.extraction_detail, name='extraction_detail'),
]