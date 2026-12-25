from django.db import models
from django.conf import settings

# Create your models here.
LEVEL_COURSE = [
    ('beginner', 'Beginner'), # ibtidoi
    ('intermediate','Intermediate'), # miyona
    ('advanced','Advanced')#peshrafta
]
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self):
            return f'{self.name}'
    
class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category,on_delete=models.CASCADE, related_name='courses')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE, related_name='courses')
    level = models.CharField(max_length=20, choices=LEVEL_COURSE, blank=True)
    price =models.PositiveIntegerField(default=0)
    photo = models.ImageField(upload_to='courses/')
    is_published = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
            return f'{self.title}'
    
class Lesson(models.Model):
    course = models.ForeignKey(Course,on_delete=models.CASCADE, related_name='lessons')
    number =  models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)
    content = models.TextField()
    video_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return f'{self.title}'
    
class Review(models.Model):
    course = models.ForeignKey(Course,on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=[(1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5')])
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return f'{self.author}'
    