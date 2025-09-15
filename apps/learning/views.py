from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from utils.response import APIResponse
from .models import Enrollment, LessonProgress, Certificate
from .serializers import (
    EnrollmentSerializer,
    EnrollmentCreateSerializer,
    LessonProgressSerializer,
    LessonProgressUpdateSerializer,
    CertificateSerializer
)
from apps.courses.models import Course, Lesson

# ==================== ENROLLMENT VIEWS ====================


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_enrollments(request):
    """Lấy danh sách khóa học đã đăng ký của user"""
    enrollments = Enrollment.objects.filter(
        user=request.user).order_by('-enrolled_at')

    return APIResponse.paginated_response(
        queryset=enrollments,
        serializer_class=EnrollmentSerializer,
        request=request,
        message="Lấy danh sách khóa học đã đăng ký thành công"
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enroll_course(request, course_slug):
    """Đăng ký khóa học"""
    course = get_object_or_404(Course, slug=course_slug, is_published=True)

    # Kiểm tra đã đăng ký chưa
    if Enrollment.objects.filter(user=request.user, course=course).exists():
        return APIResponse.error(
            message="Bạn đã đăng ký khóa học này rồi",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    serializer = EnrollmentCreateSerializer(
        data={},
        context={'request': request, 'course': course}
    )

    if serializer.is_valid():
        enrollment = serializer.save()

        # Tạo LessonProgress cho tất cả lessons
        lessons = course.lessons.filter(is_published=True)
        for lesson in lessons:
            LessonProgress.objects.create(
                user=request.user,
                lesson=lesson,
                enrollment=enrollment
            )

        enrollment_data = EnrollmentSerializer(
            enrollment, context={'request': request}).data

        return APIResponse.success(
            data=enrollment_data,
            message="Đăng ký khóa học thành công",
            status_code=status.HTTP_201_CREATED
        )

    return APIResponse.error(
        message="Đăng ký khóa học thất bại",
        errors=serializer.errors
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_enrollment_detail(request, course_slug):
    """Lấy chi tiết đăng ký khóa học"""
    course = get_object_or_404(Course, slug=course_slug)
    enrollment = get_object_or_404(
        Enrollment, user=request.user, course=course)

    serializer = EnrollmentSerializer(enrollment, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy chi tiết đăng ký thành công"
    )

# ==================== LESSON PROGRESS VIEWS ====================


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_lesson_progress(request, course_slug):
    """Lấy tiến độ học tập của khóa học"""
    course = get_object_or_404(Course, slug=course_slug)
    enrollment = get_object_or_404(
        Enrollment, user=request.user, course=course)

    progress_list = LessonProgress.objects.filter(
        user=request.user,
        lesson__course=course
    ).order_by('lesson__lesson_order')

    serializer = LessonProgressSerializer(
        progress_list, many=True, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy tiến độ học tập thành công"
    )


@api_view(['POST', 'PUT'])
@permission_classes([IsAuthenticated])
def update_lesson_progress(request, course_slug, lesson_slug):
    """Cập nhật tiến độ bài học"""
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)

    # Kiểm tra đã enroll chưa
    enrollment = get_object_or_404(
        Enrollment, user=request.user, course=course)

    # Lấy hoặc tạo lesson progress
    progress, created = LessonProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson,
        enrollment=enrollment
    )

    serializer = LessonProgressUpdateSerializer(
        progress,
        data=request.data,
        partial=True,
        context={'request': request}
    )

    if serializer.is_valid():
        progress = serializer.save()
        progress_data = LessonProgressSerializer(
            progress, context={'request': request}).data

        return APIResponse.success(
            data=progress_data,
            message="Cập nhật tiến độ bài học thành công"
        )

    return APIResponse.error(
        message="Cập nhật tiến độ thất bại",
        errors=serializer.errors
    )

# ==================== CERTIFICATE VIEWS ====================


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_certificates(request):
    """Lấy danh sách chứng chỉ của user"""
    certificates = Certificate.objects.filter(
        user=request.user,
        is_active=True
    ).order_by('-issued_date')

    serializer = CertificateSerializer(
        certificates, many=True, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy danh sách chứng chỉ thành công"
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_certificate_detail(request, certificate_code):
    """Lấy chi tiết chứng chỉ theo mã"""
    certificate = get_object_or_404(
        Certificate,
        certificate_code=certificate_code,
        user=request.user,
        is_active=True
    )

    serializer = CertificateSerializer(
        certificate, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy chi tiết chứng chỉ thành công"
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_certificate(request, certificate_code):
    """Download chứng chỉ (trả về thông tin để frontend generate PDF)"""
    certificate = get_object_or_404(
        Certificate,
        certificate_code=certificate_code,
        user=request.user,
        is_active=True
    )

    certificate_data = {
        'certificate_code': certificate.certificate_code,
        'user_name': certificate.user.full_name,
        'course_title': certificate.course.title,
        'instructor_name': certificate.course.instructor.full_name,
        'issued_date': certificate.issued_date.strftime('%d/%m/%Y'),
        'completion_date': certificate.enrollment.completed_at.strftime('%d/%m/%Y') if certificate.enrollment.completed_at else None,
        'course_duration': certificate.course.duration_hours,
    }

    return APIResponse.success(
        data=certificate_data,
        message="Lấy thông tin chứng chỉ để tải xuống thành công"
    )

# ==================== DASHBOARD & STATISTICS ====================


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_learning_dashboard(request):
    """Lấy thông tin dashboard học tập của user"""
    user = request.user

    # Thống kê tổng quan
    total_enrollments = Enrollment.objects.filter(user=user).count()
    completed_courses = Enrollment.objects.filter(
        user=user, is_completed=True).count()
    in_progress_courses = Enrollment.objects.filter(
        user=user, is_completed=False).count()
    total_certificates = Certificate.objects.filter(
        user=user, is_active=True).count()

    # Khóa học đang học gần đây
    recent_enrollments = Enrollment.objects.filter(
        user=user).order_by('-enrolled_at')[:5]
    recent_data = EnrollmentSerializer(
        recent_enrollments, many=True, context={'request': request}).data

    # Tiến độ học tập gần đây
    recent_progress = LessonProgress.objects.filter(
        user=user,
        updated_at__gte=timezone.now() - timezone.timedelta(days=7)
    ).order_by('-updated_at')[:10]

    progress_data = LessonProgressSerializer(
        recent_progress, many=True, context={'request': request}).data

    dashboard_data = {
        'statistics': {
            'total_enrollments': total_enrollments,
            'completed_courses': completed_courses,
            'in_progress_courses': in_progress_courses,
            'total_certificates': total_certificates,
        },
        'recent_enrollments': recent_data,
        'recent_progress': progress_data,
    }

    return APIResponse.success(
        data=dashboard_data,
        message="Lấy thông tin dashboard thành công"
    )
