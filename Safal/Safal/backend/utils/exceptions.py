"""
Custom exception handler for Django REST Framework
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error responses.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Customize the response data
        custom_response_data = {
            'success': False,
            'error': {
                'message': str(exc),
                'status_code': response.status_code,
            }
        }

        # If the response has data, include it
        if hasattr(response, 'data'):
            if isinstance(response.data, dict):
                custom_response_data['error']['details'] = response.data
            else:
                custom_response_data['error']['details'] = response.data

        response.data = custom_response_data
        return response

    # Handle unexpected exceptions
    logger.exception(f"Unexpected error: {exc}")
    
    return Response(
        {
            'success': False,
            'error': {
                'message': 'An unexpected error occurred. Please try again later.',
                'status_code': 500,
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )
