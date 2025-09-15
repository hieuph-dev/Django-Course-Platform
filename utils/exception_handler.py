# utils/exception_handler.py
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        custom_response_data = {
            'success': False,
            'message': 'Có lỗi xảy ra',
            'errors': response.data
        }

        if response.status_code == 404:
            custom_response_data['message'] = 'Không tìm thấy tài nguyên'
        elif response.status_code == 403:
            custom_response_data['message'] = 'Không có quyền truy cập'
        elif response.status_code == 401:
            custom_response_data['message'] = 'Chưa đăng nhập'
        elif response.status_code == 500:
            custom_response_data['message'] = 'Lỗi server'
            logger.error(f"Server Error: {exc}")

        response.data = custom_response_data

    return response
