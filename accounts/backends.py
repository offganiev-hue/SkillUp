from django.contrib.auth.backends import ModelBackend
from .models import User

class EmailOrUsername(ModelBackend):
    def authenticate(self, request, username = None,  password = None,  **kwargs):
        if not username or not password:
            return

        if '@' in username:
            user = User.objects.filter(email__iexact=username).first()
        else:
            user = User.objects.filter(username=username).first()


        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        
        return 