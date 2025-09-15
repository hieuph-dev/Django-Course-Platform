from rest_framework import serializers
from .models import Category, Course, Lesson, Review
from apps.users.serializers import UserProfileSerializer

class CategorySerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    course_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'image_url', 
                 'is_active', 'course_count', 'created_at']
    
    def get_image_url(self, obj):
        if obj.image:
            return self.context['request'].build_absolute_uri(obj.image.url)
        return None
    
    def get_course_count(self, obj):
        return obj.course_set.filter(is_published=True).count()

class CategoryCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['name', 'description', 'image', 'is_active']
    
    def create(self, validated_data):
        return Category.objects.create(**validated_data)

class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'slug', 'content', 'video_url', 'duration_minutes',
                 'lesson_order', 'is_preview', 'is_published', 'created_at']

class LessonCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['title', 'content', 'video_url', 'duration_minutes', 
                 'lesson_order', 'is_preview', 'is_published']
    
    def create(self, validated_data):
        course = self.context['course']
        return Lesson.objects.create(course=course, **validated_data)

class ReviewSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_avatar = serializers.SerializerMethodField()
    
    class Meta:
        model = Review
        fields = ['id', 'user', 'user_name', 'user_avatar', 'rating', 'comment', 
                 'is_published', 'created_at', 'updated_at']
    
    def get_user_avatar(self, obj):
        if obj.user.avatar:
            return self.context['request'].build_absolute_uri(obj.user.avatar.url)
        return None

class ReviewCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
    
    def create(self, validated_data):
        user = self.context['request'].user
        course = self.context['course']
        return Review.objects.create(user=user, course=course, **validated_data)

class CourseListSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(source='instructor.full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    thumbnail_url = serializers.SerializerMethodField()
    formatted_price = serializers.SerializerMethodField()
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    
    class Meta:
        model = Course
        fields = ['id', 'title', 'slug', 'short_description', 'thumbnail', 'thumbnail_url',
                 'price', 'formatted_price', 'instructor_name', 'category_name', 
                 'level', 'level_display', 'duration_hours', 'rating_avg', 'enrolled_count',
                 'is_featured', 'created_at']
    
    def get_thumbnail_url(self, obj):
        if obj.thumbnail:
            return self.context['request'].build_absolute_uri(obj.thumbnail.url)
        return None
    
    def get_formatted_price(self, obj):
        return f"{obj.price:,.0f} VNĐ"

class CourseDetailSerializer(serializers.ModelSerializer):
    instructor = UserProfileSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    lessons = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()
    formatted_price = serializers.SerializerMethodField()
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    total_lessons = serializers.SerializerMethodField()
    is_enrolled = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = ['id', 'title', 'slug', 'description', 'short_description', 
                 'thumbnail', 'thumbnail_url', 'price', 'formatted_price',
                 'instructor', 'category', 'level', 'level_display', 'duration_hours',
                 'rating_avg', 'enrolled_count', 'is_featured', 'is_published',
                 'total_lessons', 'lessons', 'reviews', 'is_enrolled', 'created_at']
    
    def get_thumbnail_url(self, obj):
        if obj.thumbnail:
            return self.context['request'].build_absolute_uri(obj.thumbnail.url)
        return None
    
    def get_formatted_price(self, obj):
        return f"{obj.price:,.0f} VNĐ"
    
    def get_total_lessons(self, obj):
        return obj.lessons.filter(is_published=True).count()
    
    def get_lessons(self, obj):
        request = self.context.get('request')
        user = request.user if request else None
        
        # Nếu chưa đăng nhập, chỉ hiện lessons preview
        if not user or not user.is_authenticated:
            lessons = obj.lessons.filter(is_published=True, is_preview=True)
        # Nếu đã enroll hoặc là instructor/admin
        elif (user.is_authenticated and 
              (obj.enrollment_set.filter(user=user).exists() or 
               obj.instructor == user or 
               user.role == 'admin')):
            lessons = obj.lessons.filter(is_published=True)
        else:
            lessons = obj.lessons.filter(is_published=True, is_preview=True)
        
        return LessonSerializer(lessons, many=True, context=self.context).data
    
    def get_reviews(self, obj):
        reviews = obj.review_set.filter(is_published=True)[:5]  # Lấy 5 reviews mới nhất
        return ReviewSerializer(reviews, many=True, context=self.context).data
    
    def get_is_enrolled(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.enrollment_set.filter(user=request.user).exists()
        return False

class CourseCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ['title', 'description', 'short_description', 'thumbnail', 'price',
                 'category', 'level', 'duration_hours', 'is_published', 'is_featured']
    
    def create(self, validated_data):
        instructor = self.context['request'].user
        return Course.objects.create(instructor=instructor, **validated_data)
    
    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError('Giá không được âm')
        return value