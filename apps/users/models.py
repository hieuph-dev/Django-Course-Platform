from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Quản trị viên'),
        ('instructor', 'Giảng viên'),
        ('student', 'Học viên'),
        ('guest', 'Khách'),
    ]

    full_name = models.CharField(max_length=100, verbose_name="Họ và tên")
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name="Ảnh đại diện")
    phone = models.CharField(max_length=15, null=True, blank=True, verbose_name="Số điện thoại")
    bio = models.TextField(null=True, blank=True, verbose_name="Giới thiệu")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student', verbose_name="Vai trò")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Ngày tạo")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Ngày cập nhật")

    class Meta:
        verbose_name = "Người dùng"
        verbose_name_plural = "Người dùng"
        db_table = 'users'

    def __str__(self):
        return f"{self.full_name} ({self.username})"
