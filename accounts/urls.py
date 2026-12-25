from django.urls import path
from .views import *
urlpatterns = [
    path('register/',register_view,name='register'),
    path('login/',login_view,name='login'),
    path('logout/',logout_view,name='logout'),
    path('verify/<int:pk>/',verify_email,name='verify'),
    path('resend/<int:pk>/',resend_code,name='resend'),
    
    
]
