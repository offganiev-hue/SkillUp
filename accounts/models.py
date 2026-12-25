from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.
CITY_CHOICES = [
    ('tashkent', 'Tashkent'),
    ('samarkand', 'Samarkand'),
    ('bukhara', 'Bukhara'),
    ('andijan', 'Andijan'),
    ('namangan', 'Namangan'),
    ('fergana', 'Fergana'),
    ('other', 'Other'),
]
class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=13, blank=True)
    city = models.CharField(max_length=20, choices=CITY_CHOICES, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    bio = models.TextField(blank=True)
    def __str__(self):
            return f'{self.email}'

    
class EmailCode(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE, related_name='codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
            return f'{self.user.username}'
    