from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.db.models import Q, Avg
from utils.response import APIResponse
from .models import Category, Course, Lesson, Review
from .serializers import (
    CategorySerializer,
    CategoryCreateUpdateSerializer,
    CourseListSerializer,
    CourseDetailSerializer,
    CourseCreateUpdateSerializer,
    LessonSerializer,
    LessonCreateUpdateSerializer,
    ReviewSerializer,
    ReviewCreateUpdateSerializer
)

# ==================== CATEGORY VIEWS ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def get_categories(request):
    """Lấy danh sách danh mục"""
    categories = Category.objects.filter(is_active=True).order_by('name')
    return APIResponse.paginated_response(
        queryset=categories,
        serializer_class=CategorySerializer,
        request=request,
        message="Lấy danh sách danh mục thành công"
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def create_category(request):
    """Tạo danh mục mới (chỉ admin/instructor)"""
    if request.user.role not in ['admin', 'instructor']:
        return APIResponse.error(
            message="Bạn không có quyền tạo danh mục",
            status_code=status.HTTP_403_FORBIDDEN
        )

    serializer = CategoryCreateUpdateSerializer(data=request.data)
    if serializer.is_valid():
        category = serializer.save()
        category_data = CategorySerializer(category, context={'request': request}).data

        return APIResponse.success(
            data=category_data,
            message="Tạo danh mục thành công",
            status_code=status.HTTP_201_CREATED
        )

    return APIResponse.error(
        message="Tạo danh mục thất bại",
        errors=serializer.errors
    )

# ==================== COURSE VIEWS ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def get_courses(request):
    """Lấy danh sách khóa học với filter và search"""
    courses = Course.objects.filter(is_published=True)

    # Filter theo category
    category = request.GET.get('category')
    if category:
        courses = courses.filter(category__slug=category)

    # Filter theo level
    level = request.GET.get('level')
    if level:
        courses = courses.filter(level=level)

    # Filter theo instructor
    instructor = request.GET.get('instructor')
    if instructor:
        courses = courses.filter(instructor__id=instructor)

    # Search
    search = request.GET.get('search')
    if search:
        courses = courses.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(instructor__full_name__icontains=search)
        )

    # Filter theo giá
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        courses = courses.filter(price__gte=min_price)
    if max_price:
        courses = courses.filter(price__lte=max_price)

    # Sắp xếp
    ordering = request.GET.get('ordering', '-created_at')
    if ordering in ['price', '-price', 'rating_avg', '-rating_avg', 'enrolled_count', '-enrolled_count']:
        courses = courses.order_by(ordering)
    else:
        courses = courses.order_by('-created_at')

    return APIResponse.paginated_response(
        queryset=courses,
        serializer_class=CourseListSerializer,
        request=request,
        message="Lấy danh sách khóa học thành công"
    )

@api_view(['GET'])
@permission_classes([AllowAny])
def get_featured_courses(request):
    """Lấy khóa học nổi bật"""
    courses = Course.objects.filter(is_published=True, is_featured=True)[:6]
    serializer = CourseListSerializer(courses, many=True, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy khóa học nổi bật thành công"
    )

@api_view(['GET'])
@permission_classes([AllowAny])
def get_course_detail(request, slug):
    """Lấy chi tiết khóa học"""
    course = get_object_or_404(Course, slug=slug, is_published=True)
    serializer = CourseDetailSerializer(course, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy chi tiết khóa học thành công"
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def create_course(request):
    """Tạo khóa học mới (chỉ instructor/admin)"""
    if request.user.role not in ['admin', 'instructor']:
        return APIResponse.error(
            message="Bạn không có quyền tạo khóa học",
            status_code=status.HTTP_403_FORBIDDEN
        )

    serializer = CourseCreateUpdateSerializer(
        data=request.data,
        context={'request': request}
    )

    if serializer.is_valid():
        course = serializer.save()
        course_data = CourseDetailSerializer(course, context={'request': request}).data

        return APIResponse.success(
            data=course_data,
            message="Tạo khóa học thành công",
            status_code=status.HTTP_201_CREATED
        )

    return APIResponse.error(
        message="Tạo khóa học thất bại",
        errors=serializer.errors
    )

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_course(request, slug):
    """Cập nhật khóa học"""
    course = get_object_or_404(Course, slug=slug)

    # Chỉ instructor của khóa học hoặc admin mới được update
    if request.user != course.instructor and request.user.role != 'admin':
        return APIResponse.error(
            message="Bạn không có quyền chỉnh sửa khóa học này",
            status_code=status.HTTP_403_FORBIDDEN
        )

    serializer = CourseCreateUpdateSerializer(
        course,
        data=request.data,
        partial=True,
        context={'request': request}
    )

    if serializer.is_valid():
        course = serializer.save()
        course_data = CourseDetailSerializer(course, context={'request': request}).data

        return APIResponse.success(
            data=course_data,
            message="Cập nhật khóa học thành công"
        )

    return APIResponse.error(
        message="Cập nhật khóa học thất bại",
        errors=serializer.errors
    )

# ==================== LESSON VIEWS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_course_lessons(request, course_slug):
    """Lấy danh sách bài học của khóa học"""
    course = get_object_or_404(Course, slug=course_slug)

    # Kiểm tra quyền xem lessons
    can_view_all = (
        request.user == course.instructor or
        request.user.role == 'admin' or
        course.enrollment_set.filter(user=request.user).exists()
    )

    if can_view_all:
        lessons = course.lessons.filter(is_published=True)
    else:
        lessons = course.lessons.filter(is_published=True, is_preview=True)

    serializer = LessonSerializer(lessons, many=True, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy danh sách bài học thành công"
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_lesson_detail(request, course_slug, lesson_slug):
    """Lấy chi tiết bài học"""
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)

    # Kiểm tra quyền xem lesson
    can_view = (
        request.user == course.instructor or
        request.user.role == 'admin' or
        course.enrollment_set.filter(user=request.user).exists() or
        lesson.is_preview
    )

    if not can_view:
        return APIResponse.error(
            message="Bạn cần đăng ký khóa học để xem bài học này",
            status_code=status.HTTP_403_FORBIDDEN
        )

    serializer = LessonSerializer(lesson, context={'request': request})

    return APIResponse.success(
        data=serializer.data,
        message="Lấy chi tiết bài học thành công"
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_lesson(request, course_slug):
    """Tạo bài học mới"""
    course = get_object_or_404(Course, slug=course_slug)

    # Chỉ instructor của khóa học hoặc admin mới được tạo lesson
    if request.user != course.instructor and request.user.role != 'admin':
        return APIResponse.error(
            message="Bạn không có quyền tạo bài học cho khóa học này",
            status_code=status.HTTP_403_FORBIDDEN
        )

    serializer = LessonCreateUpdateSerializer(
        data=request.data,
        context={'request': request, 'course': course}
    )

    if serializer.is_valid():
        lesson = serializer.save()
        lesson_data = LessonSerializer(lesson, context={'request': request}).data

        return APIResponse.success(
            data=lesson_data,
            message="Tạo bài học thành công",
            status_code=status.HTTP_201_CREATED
        )

    return APIResponse.error(
        message="Tạo bài học thất bại",
        errors=serializer.errors
    )

# ==================== REVIEW VIEWS ====================

@api_view(['GET'])
@permission_classes([AllowAny])
def get_course_reviews(request, course_slug):
    """Lấy đánh giá của khóa học"""
    course = get_object_or_404(Course, slug=course_slug)
    reviews = course.review_set.filter(is_published=True).order_by('-created_at')

    return APIResponse.paginated_response(
        queryset=reviews,
        serializer_class=ReviewSerializer,
        request=request,
        message="Lấy đánh giá khóa học thành công"
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_review(request, course_slug):
    """Tạo đánh giá cho khóa học"""
    course = get_object_or_404(Course, slug=course_slug)

    # Kiểm tra đã enroll chưa
    if not course.enrollment_set.filter(user=request.user).exists():
        return APIResponse.error(
            message="Bạn cần đăng ký khóa học để đánh giá",
            status_code=status.HTTP_403_FORBIDDEN
        )

    # Kiểm tra đã review chưa
    if Review.objects.filter(user=request.user, course=course).exists():
        return APIResponse.error(
            message="Bạn đã đánh giá khóa học này rồi",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    serializer = ReviewCreateUpdateSerializer(
        data=request.data,
        context={'request': request, 'course': course}
    )

    if serializer.is_valid():
        review = serializer.save()

        # Cập nhật rating trung bình của course
        avg_rating = course.review_set.filter(is_published=True).aggregate(
            avg=Avg('rating')
        )['avg']
        course.rating_avg = avg_rating or 0
        course.save()

        review_data = ReviewSerializer(review, context={'request': request}).data

        return APIResponse.success(
            data=review_data,
            message="Tạo đánh giá thành công",
            status_code=status.HTTP_201_CREATED
        )

    return APIResponse.error(
        message="Tạo đánh giá thất bại",
        errors=serializer.errors
    )
