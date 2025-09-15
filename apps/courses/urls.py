from django.urls import path
from .views import (
    # Categories
    get_categories,
    create_category,

    # Courses
    get_courses,
    get_featured_courses,
    get_course_detail,
    create_course,
    update_course,

    # Lessons
    get_course_lessons,
    get_lesson_detail,
    create_lesson,

    # Reviews
    get_course_reviews,
    create_review,
)

urlpatterns = [
    # Categories
    path('categories/', get_categories, name='categories'),
    path('categories/create/', create_category, name='create-category'),

    # Courses
    path('', get_courses, name='courses'),
    path('featured/', get_featured_courses, name='featured-courses'),
    path('create/', create_course, name='create-course'),
    path('<slug:slug>/', get_course_detail, name='course-detail'),
    path('<slug:slug>/update/', update_course, name='update-course'),

    # Lessons
    path('<slug:course_slug>/lessons/',
         get_course_lessons, name='course-lessons'),
    path('<slug:course_slug>/lessons/create/',
         create_lesson, name='create-lesson'),
    path('<slug:course_slug>/lessons/<slug:lesson_slug>/',
         get_lesson_detail, name='lesson-detail'),

    # Reviews
    path('<slug:course_slug>/reviews/',
         get_course_reviews, name='course-reviews'),
    path('<slug:course_slug>/reviews/create/',
         create_review, name='create-review'),
]
