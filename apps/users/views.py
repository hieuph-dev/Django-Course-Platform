from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from django.contrib.auth import update_session_auth_hash
from utils.response import APIResponse
from .models import User
from .serializers import (
    UserProfileSerializer,
    UserUpdateSerializer,
    ChangePasswordSerializer
)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """Lấy thông tin profile của user hiện tại"""
    serializer = UserProfileSerializer(request.user, context={'request': request})
    return APIResponse.success(
        data=serializer.data,
        message="Lấy thông tin profile thành công"
    )

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_profile(request):
    """Cập nhật thông tin profile"""
    serializer = UserUpdateSerializer(
        request.user,
        data=request.data,
        partial=True,
        context={'request': request}
    )

    if serializer.is_valid():
        user = serializer.save()
        user_data = UserProfileSerializer(user, context={'request': request}).data

        return APIResponse.success(
            data=user_data,
            message="Cập nhật profile thành công"
        )

    return APIResponse.error(
        message="Cập nhật profile thất bại",
        errors=serializer.errors
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """Đổi mật khẩu"""
    serializer = ChangePasswordSerializer(
        data=request.data,
        context={'request': request}
    )

    if serializer.is_valid():
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()

        # Cập nhật session để user không bị logout
        update_session_auth_hash(request, user)

        return APIResponse.success(message="Đổi mật khẩu thành công")

    return APIResponse.error(
        message="Đổi mật khẩu thất bại",
        errors=serializer.errors
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_instructors(request):
    """Lấy danh sách giảng viên"""
    instructors = User.objects.filter(role='instructor', is_active=True)

    return APIResponse.paginated_response(
        queryset=instructors,
        serializer_class=UserProfileSerializer,
        request=request,
        message="Lấy danh sách giảng viên thành công"
    )
