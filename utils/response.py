# utils/response.py
import os
from rest_framework.response import Response
from rest_framework import status

class APIResponse:
    @staticmethod
    def success(data=None, message="Thành công", status_code=status.HTTP_200_OK):
        return Response({
            'success': True,
            'message': message,
            'data': data
        }, status=status_code)

    @staticmethod
    def error(message="Có lỗi xảy ra", errors=None, status_code=status.HTTP_400_BAD_REQUEST):
        return Response({
            'success': False,
            'message': message,
            'errors': errors
        }, status=status_code)

    @staticmethod
    def paginated_response(queryset, serializer_class, request, message="Lấy dữ liệu thành công"):
        from rest_framework.pagination import PageNumberPagination

        paginator = PageNumberPagination()
        paginator.page_size = 20
        page = paginator.paginate_queryset(queryset, request)

        if page is not None:
            serializer = serializer_class(page, many=True, context={'request': request})
            return Response({
                'success': True,
                'message': message,
                'data': {
                    'results': serializer.data,
                    'pagination': {
                        'count': paginator.page.paginator.count,
                        'num_pages': paginator.page.paginator.num_pages,
                        'current_page': paginator.page.number,
                        'page_size': paginator.page_size,
                        'has_next': paginator.page.has_next(),
                        'has_previous': paginator.page.has_previous(),
                    }
                }
            })

        serializer = serializer_class(queryset, many=True, context={'request': request})
        return APIResponse.success(serializer.data, message)
