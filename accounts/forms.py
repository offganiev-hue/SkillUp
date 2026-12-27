from django import forms
from .models import User

class ProfileForm(forms.ModelForm):# формро аз модел месозад 
    class Meta:
        model = User # модели усеро мегирад
        fields = ['first_name','last_name','phone','city','bio','avatar'] # кадом майдонхоро усер мебинад 
