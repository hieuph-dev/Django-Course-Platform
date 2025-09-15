from rest_framework import serializers
from django.utils import timezone
from .models import Enrollment, LessonProgress, Certificate
from apps.courses.serializers import CourseListSerializer, LessonSerializer

class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseListSerializer(read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    instructor_name = serializers.CharField(source='course.instructor.full_name', read_only=True)
    total_lessons = serializers.SerializerMethodField()
    completed_lessons = serializers.SerializerMethodField()
    
    class Meta:
        model = Enrollment
        fields = ['id', 'course', 'course_title', 'instructor_name', 'enrolled_at',
                 'completed_at', 'progress_percentage', 'is_completed', 
                 'total_lessons', 'completed_lessons']
    
    def get_total_lessons(self, obj):
        return obj.course.lessons.filter(is_published=True).count()
    
    def get_completed_lessons(self, obj):
        return LessonProgress.objects.filter(
            enrollment=obj, 
            is_completed=True
        ).count()

class EnrollmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = []  # Không cần fields vì chỉ tạo enrollment
    
    def create(self, validated_data):
        user = self.context['request'].user
        course = self.context['course']
        
        # Kiểm tra đã enroll chưa
        if Enrollment.objects.filter(user=user, course=course).exists():
            raise serializers.ValidationError('Bạn đã đăng ký khóa học này rồi')
        
        enrollment = Enrollment.objects.create(user=user, course=course)
        
        # Tăng enrolled_count của course
        course.enrolled_count += 1
        course.save()
        
        return enrollment

class LessonProgressSerializer(serializers.ModelSerializer):
    lesson = LessonSerializer(read_only=True)
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    lesson_duration = serializers.IntegerField(source='lesson.duration_minutes', read_only=True)
    
    class Meta:
        model = LessonProgress
        fields = ['id', 'lesson', 'lesson_title', 'lesson_duration', 'is_completed',
                 'completed_at', 'watch_duration', 'created_at', 'updated_at']

class LessonProgressUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonProgress
        fields = ['is_completed', 'watch_duration']
    
    def update(self, instance, validated_data):
        if validated_data.get('is_completed') and not instance.is_completed:
            instance.completed_at = timezone.now()
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        # Cập nhật progress của enrollment
        self.update_enrollment_progress(instance.enrollment)
        
        return instance
    
    def update_enrollment_progress(self, enrollment):
        total_lessons = enrollment.course.lessons.filter(is_published=True).count()
        completed_lessons = LessonProgress.objects.filter(
            enrollment=enrollment, 
            is_completed=True
        ).count()
        
        if total_lessons > 0:
            progress = (completed_lessons / total_lessons) * 100
            enrollment.progress_percentage = progress
            
            # Nếu hoàn thành 100% thì tạo certificate
            if progress >= 100 and not enrollment.is_completed:
                enrollment.is_completed = True
                enrollment.completed_at = timezone.now()
                
                # Tạo certificate
                Certificate.objects.get_or_create(
                    user=enrollment.user,
                    course=enrollment.course,
                    enrollment=enrollment
                )
            
            enrollment.save()

class CertificateSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    instructor_name = serializers.CharField(source='course.instructor.full_name', read_only=True)
    
    class Meta:
        model = Certificate
        fields = ['id', 'user_name', 'course_title', 'instructor_name',
                 'certificate_code', 'issued_date', 'is_active']