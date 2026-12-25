from django.db import models
from django.conf import settings
from courses.models import Course,Lesson

# Create your models here.
class Enrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='enrollments')
    course = models.ForeignKey(Course, related_name='enrollments')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return self.course
    
class CompletedLesson(models.Model):
    user =models.ForeignKey(settings.AUTH_USER_MODEL, related_name='completed_lessons')
    lesson = models.ForeignKey(Lesson, related_name='completed_by')
    created_at =models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.lesson