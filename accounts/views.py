from django.shortcuts import render,redirect,get_object_or_404
import secrets
from django.core.mail import send_mail
from .models import User,EmailCode
from django.contrib.auth import authenticate,login,logout
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.password_validation import validate_password
# Create your views here.
def send_code(user):
    code = str(secrets.randbelow(900000)+100000)
    EmailCode.objects.create(code=code,user=user)
    send_mail(
        subject='SkillUp: Email confirmation',
        message=f'here your code to  confirmation your email {code}',
        from_email=None,
        recipient_list=[user.email]
    )
    
def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username','').strip()
        email = request.POST.get('email','')
        password = request.POST.get('password','')
        password2 = request.POST.get('password2','')
        error = None
        if not username or not email or not password:
            error = 'all field are requared'
        elif password!=password2:
            error = 'password doest mutch'
        else:
            not_confirmed = User.objects.filter(is_active=False,last_login=None)
            not_confirmed.filter(username=username).delete()
            not_confirmed.filter(email=email).delete()
            try:
                validate_password(password)
            except:
                error = 'password is not strong enough'
            if User.objects.filter(username=username).exists():
                error = 'this username alredy teket'
            elif User.objects.filter(email=email).exists():
                error = 'this email alredy teket'

        if error:
            return render(request,'accounts/register.html',{'error':error,'username':username,'email':email})
            
        user = User.objects.create_user(username=username,email=email,password=password2,is_active=False)
        send_code(user)
        return redirect('verify',user.pk)
    return render(request,'accounts/register.html')

def verify_email(request,pk):
    user  = get_object_or_404(User,pk=pk,is_active=False,last_login=None)
    email_code = user.codes.last()
    if request.method == "POST":
        error =None
        if timezone.now() - email_code.created_at > timedelta(minutes=10):
             error = 'the time for this code passed send code again'
        elif email_code.code != request.POST.get('code','').strip():
            error = 'wrong code'
            
        if error:
            return render(request,'accounts/verify.html',{'error':error,'pk':pk})
        user.is_active=True
        user.save()
        login(request,user=user)
        return redirect('home')
    
    return render(request,'accounts/verify.html',{'pk':pk})
    
  
def resend_code(request,pk):
    user  = get_object_or_404(User,pk=pk,is_active=False,last_login=None)
    if request.method == "POST":
        send_code(user)
    return redirect('verify',pk)
  
  
  
  
  
    
    
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username','').strip()
        password = request.POST.get('password','')
        error = None
        if not username or not password:
            error = 'all field are requared'
            
        user = authenticate(request,username=username,password=password)
        if not user:
            error = 'username or password wrong'
        else:
            login(request,user=user)
            return redirect('home')
        if error:
            
            return render(request,'accounts/login.html',{'error':error  ,'username':username})
        
    return render(request,'accounts/login.html')
    
    
def logout_view(request):
    if request.method == "POST":
        logout(request)
        
    return redirect('login')