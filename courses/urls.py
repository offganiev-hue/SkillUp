from django.urls import path
from .views import *
urlpatterns = [
    path('',home,name='home'),
    path('courses/',home,name='course-list'),
    path('categories/',categories,name='categories'),
    path('category/<int:pk>/',category_detail,name='category-detail'),
    path('my-courses/',my_courses,name='my-courses'),
    path('course-create/',course_create,name='course-create'),
    path('course/<int:pk>/',course_detail,name='course-detail'),
    path('course-update/<int:pk>/',course_update,name='course-update'),
    path('course-delete/<int:pk>/',course_delete,name='course-delete'),
    path('course-publish/<int:pk>/',course_publish,name='course-publish'),
    path('lesson-create/<int:pk>/',lesson_create,name='lesson-create'),
    path('lesson-update/<int:pk>/',lesson_update,name='lesson-update'),
    path('lesson-delete/<int:pk>/',lesson_delete,name='lesson-delete'),
    path('lesson/<int:pk>/',lesson_detail,name='lesson-detail'),
    path('review-create/<int:pk>/',review_create,name='review-create'),
    path('review-delete/<int:pk>/',review_delete,name='review-delete'),
]
