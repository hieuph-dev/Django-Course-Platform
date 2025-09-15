from django.db import models
from django.utils.text import slugify
from apps.users.models import User

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Tên danh mục")
    slug = models.SlugField(unique=True, verbose_name="Đường dẫn")
    description = models.TextField(null=True, blank=True, verbose_name="Mô tả")
    image = models.ImageField(upload_to='categories/', null=True, blank=True, verbose_name="Hình ảnh")
    is_active = models.BooleanField(default=True, verbose_name="Hiển thị")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ngày cập nhật")

    class Meta:
        verbose_name = "Danh mục"
        verbose_name_plural = "Danh mục"
        db_table = 'categories'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Course(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Cơ bản'),
        ('intermediate', 'Trung bình'),
        ('advanced', 'Nâng cao'),
    ]

    title = models.CharField(max_length=200, verbose_name="Tiêu đề khóa học")
    slug = models.SlugField(unique=True, verbose_name="Đường dẫn")
    description = models.TextField(verbose_name="Mô tả chi tiết")
    short_description = models.CharField(max_length=500, verbose_name="Mô tả ngắn")
    thumbnail = models.ImageField(upload_to='courses/', verbose_name="Ảnh đại diện")
    price = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="Giá (VNĐ)")
    instructor = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Giảng viên")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Danh mục")
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, verbose_name="Cấp độ")
    duration_hours = models.IntegerField(default=0, verbose_name="Thời lượng (giờ)")
    is_published = models.BooleanField(default=False, verbose_name="Đã xuất bản")
    is_featured = models.BooleanField(default=False, verbose_name="Nổi bật")
    rating_avg = models.DecimalField(max_digits=2, decimal_places=1, default=0, verbose_name="Điểm trung bình")
    enrolled_count = models.IntegerField(default=0, verbose_name="Số học viên")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ngày cập nhật")

    class Meta:
        verbose_name = "Khóa học"
        verbose_name_plural = "Khóa học"
        db_table = 'courses'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons', verbose_name="Khóa học")
    title = models.CharField(max_length=200, verbose_name="Tiêu đề bài học")
    slug = models.SlugField(verbose_name="Đường dẫn")
    content = models.TextField(verbose_name="Nội dung bài học")
    video_url = models.URLField(null=True, blank=True, verbose_name="Link video")
    duration_minutes = models.IntegerField(default=0, verbose_name="Thời lượng (phút)")
    lesson_order = models.PositiveIntegerField(verbose_name="Thứ tự")
    is_preview = models.BooleanField(default=False, verbose_name="Cho phép xem trước")
    is_published = models.BooleanField(default=True, verbose_name="Đã xuất bản")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ngày cập nhật")

    class Meta:
        verbose_name = "Bài học"
        verbose_name_plural = "Bài học"
        db_table = 'lessons'
        ordering = ['lesson_order']
        unique_together = ['course', 'slug']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Người dùng")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Khóa học")
    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name="Điểm đánh giá")
    comment = models.TextField(verbose_name="Bình luận")
    is_published = models.BooleanField(default=True, verbose_name="Hiển thị")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ngày cập nhật")

    class Meta:
        verbose_name = "Đánh giá"
        verbose_name_plural = "Đánh giá"
        db_table = 'reviews'
        unique_together = ['user', 'course']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.full_name} - {self.course.title} ({self.rating}⭐)"
