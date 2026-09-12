"""
Standardized response classes for Pesacore API.
"""
from rest_framework.response import Response
from rest_framework import status
from typing import Any, Dict, Optional


def success_response(
    message: str = "Success",
    data: Any = None,
    status_code: int = status.HTTP_200_OK,
    **kwargs
) -> Response:
    """
    Return success response.
    """
    response_data = {
        'success': True,
        'message': message,
        'data': data,
        **kwargs
    }
    return Response(response_data, status=status_code)


def error_response(
    message: str = "Error",
    errors: Optional[Dict] = None,
    status_code: int = status.HTTP_400_BAD_REQUEST,
    **kwargs
) -> Response:
    """
    Return error response.
    """
    response_data = {
        'success': False,
        'message': message,
        'errors': errors or {},
        **kwargs
    }
    return Response(response_data, status=status_code)


class APIResponse:
    """
    Standardized API response helper.
    """
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "Success",
        status_code: int = status.HTTP_200_OK,
        **kwargs
    ) -> Response:
        """
        Return success response.
        """
        response_data = {
            'success': True,
            'message': message,
            'data': data,
            **kwargs
        }
        return Response(response_data, status=status_code)
    
    @staticmethod
    def error(
        message: str = "Error",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        errors: Optional[Dict] = None,
        **kwargs
    ) -> Response:
        """
        Return error response.
        """
        response_data = {
            'success': False,
            'message': message,
            'errors': errors or {},
            **kwargs
        }
        return Response(response_data, status=status_code)
    
    @staticmethod
    def created(
        data: Any = None,
        message: str = "Created successfully",
        **kwargs
    ) -> Response:
        """
        Return created response.
        """
        return APIResponse.success(data, message, status.HTTP_201_CREATED, **kwargs)
    
    @staticmethod
    def deleted(
        message: str = "Deleted successfully",
        **kwargs
    ) -> Response:
        """
        Return deleted response.
        """
        return APIResponse.success(None, message, status.HTTP_204_NO_CONTENT, **kwargs)
    
    @staticmethod
    def not_found(
        message: str = "Resource not found",
        **kwargs
    ) -> Response:
        """
        Return not found response.
        """
        return APIResponse.error(message, status.HTTP_404_NOT_FOUND, **kwargs)
    
    @staticmethod
    def forbidden(
        message: str = "Access denied",
        **kwargs
    ) -> Response:
        """
        Return forbidden response.
        """
        return APIResponse.error(message, status.HTTP_403_FORBIDDEN, **kwargs)
    
    @staticmethod
    def unauthorized(
        message: str = "Authentication required",
        **kwargs
    ) -> Response:
        """
        Return unauthorized response.
        """
        return APIResponse.error(message, status.HTTP_401_UNAUTHORIZED, **kwargs)
