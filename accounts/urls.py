from django.urls import path
from .views import *
urlpatterns = [
    path('register/',register_view,name='register'),
    path('login/',login_view,name='login'),
    path('logout/',logout_view,name='logout'),
    path('verify-code/<int:pk>/',verify_email,name='verify-code'),
    path('resend-code/<int:pk>/',resend_code,name='resend-code'),
    path('password-reset/',password_reset,name='password-reset'),
    path('password-reset-confirm/<int:pk>/',password_reset_confirm,name='password-reset-confirm'),
    path('profile/',profile,name='profile'),
    path('profile-edit/',profileEdit,name='profile-edit'),
    path('teacher/<int:pk>/',teacher_detail,name='teacher-detail'),
    
    
    
    
]
