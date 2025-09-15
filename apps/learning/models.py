from django.db import models
from apps.users.models import User
from apps.courses.models import Course, Lesson

class Enrollment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người dùng")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Khóa học")
    enrolled_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày đăng ký")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Ngày hoàn thành")
    progress_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="Tiến độ (%)")
    is_completed = models.BooleanField(default=False, verbose_name="Đã hoàn thành")

    class Meta:
        verbose_name = "Đăng ký học"
        verbose_name_plural = "Đăng ký học"
        db_table = 'enrollments'
        unique_together = ['user', 'course']
        ordering = ['-enrolled_at']

    def __str__(self):
        return f"{self.user.full_name} - {self.course.title}"

class LessonProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người dùng")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, verbose_name="Bài học")
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, verbose_name="Đăng ký")
    is_completed = models.BooleanField(default=False, verbose_name="Đã hoàn thành")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Thời gian hoàn thành")
    watch_duration = models.IntegerField(default=0, verbose_name="Thời gian xem (phút)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ngày cập nhật")

    class Meta:
        verbose_name = "Tiến độ bài học"
        verbose_name_plural = "Tiến độ bài học"
        db_table = 'lesson_progress'
        unique_together = ['user', 'lesson']

    def __str__(self):
        return f"{self.user.full_name} - {self.lesson.title}"

class Certificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người dùng")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Khóa học")
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, verbose_name="Đăng ký")
    certificate_code = models.CharField(max_length=50, unique=True, verbose_name="Mã chứng chỉ")
    issued_date = models.DateTimeField(auto_now_add=True, verbose_name="Ngày cấp")
    is_active = models.BooleanField(default=True, verbose_name="Trạng thái")

    class Meta:
        verbose_name = "Chứng chỉ"
        verbose_name_plural = "Chứng chỉ"
        db_table = 'certificates'
        unique_together = ['user', 'course']

    def save(self, *args, **kwargs):
        if not self.certificate_code:
            import uuid
            self.certificate_code = f"CERT-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Chứng chỉ {self.certificate_code} - {self.user.full_name}"
