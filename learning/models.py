from django.db import models
from django.conf import settings
from courses.models import Course,Lesson

# Create your models here.
class Enrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course,on_delete=models.CASCADE, related_name='enrollments')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return f'{self.course}'
    
class CompletedLesson(models.Model):
    user =models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE, related_name='completed_lessons')
    lesson = models.ForeignKey(Lesson,on_delete=models.CASCADE, related_name='completed_by')
    created_at =models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f'{self.lesson}'