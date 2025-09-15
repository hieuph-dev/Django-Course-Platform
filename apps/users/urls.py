from django.urls import path
from .views import (
    get_profile,
    update_profile,
    change_password,
    get_instructors
)

urlpatterns = [
    path('profile/', get_profile, name='user-profile'),
    path('profile/update/', update_profile, name='update-profile'),
    path('change-password/', change_password, name='change-password'),
    path('instructors/', get_instructors, name='instructors'),
]
