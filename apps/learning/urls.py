from django.urls import path
from .views import (
    # Enrollments
    get_my_enrollments,
    enroll_course,
    get_enrollment_detail,

    # Lesson Progress
    get_lesson_progress,
    update_lesson_progress,

    # Certificates
    get_my_certificates,
    get_certificate_detail,
    download_certificate,

    # Dashboard
    get_learning_dashboard,
)

urlpatterns = [
    # Dashboard
    path('dashboard/', get_learning_dashboard, name='learning-dashboard'),

    # Enrollments
    path('enrollments/', get_my_enrollments, name='my-enrollments'),
    path('enroll/<slug:course_slug>/', enroll_course, name='enroll-course'),
    path('enrollment/<slug:course_slug>/',
         get_enrollment_detail, name='enrollment-detail'),

    # Lesson Progress
    path('<slug:course_slug>/progress/',
         get_lesson_progress, name='lesson-progress'),
    path('<slug:course_slug>/lessons/<slug:lesson_slug>/progress/',
         update_lesson_progress, name='update-lesson-progress'),

    # Certificates
    path('certificates/', get_my_certificates, name='my-certificates'),
    path('certificates/<str:certificate_code>/',
         get_certificate_detail, name='certificate-detail'),
    path('certificates/<str:certificate_code>/download/',
         download_certificate, name='download-certificate'),
]
