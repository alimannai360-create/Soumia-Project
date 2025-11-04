import google.generativeai as genai
from django.conf import settings
from PIL import Image
import json
import re


class GeminiBillExtractor:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in settings")
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Try common model names in order of preference
        model_names = [
            # Gemini 2.0 Flash (preferred model)
            'models/gemini-2.0-flash',    # Primary choice
            'gemini-2.0-flash',           # Alternative naming
            
            # Fallback models if 2.0 Flash unavailable
            'models/gemini-2.5-flash',    # Backup option
            'gemini-2.5-flash',           # Alternative naming
            'models/gemini-2.5-pro',      # Last resort
            'gemini-2.5-pro',             # Alternative naming
        ]
        
        self.model = None
        self.model_name = None
        
        for model_name in model_names:
            try:
                self.model = genai.GenerativeModel(model_name)
                self.model_name = model_name
                
                # Test the model with a simple prompt
                test_response = self.model.generate_content("Hello")
                if test_response and test_response.text:
                    break
                else:
                    continue
                    
            except Exception as e:
                continue
        
        if not self.model:
            raise ValueError("Could not initialize any Gemini model. Please check your API key and internet connection.")
    
    def extract_bill_data(self, image_path):
        """
        Extract structured data from a bill/invoice image
        """
        try:
            # Open and prepare the image
            image = Image.open(image_path)
            
            # Create a detailed prompt for data extraction
            prompt = """
            Extract all the information from this bill/invoice image and return it in JSON format.
            
            Please extract the following information if available:
            
            COMPANY INFORMATION:
            - Company name
            - Company address (full address)
            - Company phone number
            - Company email
            
            CUSTOMER INFORMATION:
            - Customer/client name
            - Customer address
            - Customer phone
            - Customer email
            
            INVOICE DETAILS:
            - Invoice number
            - Invoice date (format: YYYY-MM-DD)
            - Due date (format: YYYY-MM-DD)
            
            FINANCIAL INFORMATION:
            - Currency (USD, EUR, etc.)
            - Subtotal amount (number only)
            - Tax rate (percentage)
            - Tax amount (number only)
            - Total amount (number only)
            
            LINE ITEMS:
            - List of items/services with description, quantity, unit price, and total
            
            Return the data in this exact JSON format:
            {
                "company": {
                    "name": "Company Name",
                    "address": "Full company address",
                    "phone": "Phone number",
                    "email": "Email address"
                },
                "customer": {
                    "name": "Customer name",
                    "address": "Customer address",
                    "phone": "Customer phone",
                    "email": "Customer email"
                },
                "invoice": {
                    "number": "Invoice number",
                    "date": "YYYY-MM-DD",
                    "due_date": "YYYY-MM-DD"
                },
                "financial": {
                    "currency": "USD",
                    "subtotal": 0.00,
                    "tax_rate": 0.00,
                    "tax_amount": 0.00,
                    "total": 0.00
                },
                "line_items": [
                    {
                        "description": "Item description",
                        "quantity": 1,
                        "unit_price": 0.00,
                        "total": 0.00
                    }
                ],
                "confidence": 0.95,
                "notes": "Any additional observations"
            }
            
            If any information is not visible or unclear, use empty strings for text fields and 0 for numbers.
            Be as accurate as possible and extract all visible text.
            """
            
            # Generate content using Gemini
            response = self.model.generate_content([prompt, image])
            
            # Parse the response
            return self._parse_extraction_response(response.text)
            
        except Exception as e:
            error_msg = str(e)
            
            # Handle specific error types
            if "429" in error_msg or "quota" in error_msg.lower():
                return {
                    'error': 'Rate limit exceeded',
                    'success': False,
                    'message': 'API rate limit exceeded. Please wait a few minutes and try again.'
                }
            elif "403" in error_msg or "permission" in error_msg.lower():
                return {
                    'error': 'Permission denied',
                    'success': False,
                    'message': 'API access denied. Please check your API key and permissions.'
                }
            else:
                return {
                    'error': str(e),
                    'success': False,
                    'message': f'Error extracting data from image: {str(e)}'
                }
    
    def _parse_extraction_response(self, response_text):
        """
        Parse Gemini's response and extract structured bill data
        """
        try:
            # Try to extract JSON from the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed_data = json.loads(json_str)
                
                # Validate and structure the response
                return {
                    'success': True,
                    'data': parsed_data,
                    'raw_response': response_text
                }
            else:
                # Fallback: return raw text for manual processing
                return self._fallback_extraction(response_text)
                
        except json.JSONDecodeError:
            return self._fallback_extraction(response_text)
    
    def _fallback_extraction(self, response_text):
        """
        Fallback extraction when JSON parsing fails
        """
        return {
            'success': False,
            'error': 'Could not parse structured data',
            'raw_response': response_text,
            'message': 'The AI response could not be parsed as JSON. Raw text is available for manual review.'
        }