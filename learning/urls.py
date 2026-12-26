from django.urls import path
from .views import *
urlpatterns = [
    path('enroll/<int:pk>/',enroll,name='enroll'),
    path('lesson-done/<int:pk>/',lesson_done,name='lesson-done'),
    path('my-learning/',my_learning,name='my-learning'),
]
