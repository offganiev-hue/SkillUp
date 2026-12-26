from django import forms
from .models import *

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title','description','level','price','category','photo']


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['number','title','content','video_url']


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating','text']
