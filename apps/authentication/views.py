from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login
from utils.response import APIResponse
from .serializers import CustomTokenObtainPairSerializer, LogoutSerializer
from apps.users.serializers import UserRegistrationSerializer, UserProfileSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
            return APIResponse.success(
                data=serializer.validated_data,
                message="Đăng nhập thành công"
            )
        except Exception as e:
            return APIResponse.error(
                message="Đăng nhập thất bại",
                errors=serializer.errors
            )


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """API đăng ký tài khoản mới"""
    serializer = UserRegistrationSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()

        # Tạo token cho user mới
        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        user_data = UserProfileSerializer(
            user, context={'request': request}).data

        return APIResponse.success(
            data={
                'user': user_data,
                'tokens': {
                    'access': str(access),
                    'refresh': str(refresh)
                }
            },
            message="Đăng ký thành công",
            status_code=status.HTTP_201_CREATED
        )

    return APIResponse.error(
        message="Đăng ký thất bại",
        errors=serializer.errors
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """API đăng xuất"""
    serializer = LogoutSerializer(data=request.data)

    if serializer.is_valid():
        try:
            serializer.save()
            return APIResponse.success(message="Đăng xuất thành công")
        except Exception:
            return APIResponse.error(message="Token không hợp lệ")

    return APIResponse.error(
        message="Đăng xuất thất bại",
        errors=serializer.errors
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    """Lấy thông tin profile user hiện tại"""
    serializer = UserProfileSerializer(
        request.user, context={'request': request})
    return APIResponse.success(
        data=serializer.data,
        message="Lấy thông tin profile thành công"
    )
