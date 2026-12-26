from django.shortcuts import render,redirect,get_object_or_404
import secrets
from django.core.mail import send_mail
from .models import User,EmailCode
from django.contrib.auth import authenticate,login,logout
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm
from courses.models import Review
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
            elif User.objects.filter(email__iexact=email).exists():
                error = 'this email alredy teket'

        if error:
            return render(request,'accounts/register.html',{'error':error,'username':username,'email':email})
            
        user = User.objects.create_user(username=username,email=email,password=password2,is_active=False)
        send_code(user)
        return redirect('verify-code',user.pk)
    return render(request,'accounts/register.html')

def verify_email(request,pk):
    user  = get_object_or_404(User,pk=pk,is_active=False,last_login=None)
    email_code = user.codes.last()
    if request.method == "POST":
        error =None
        if not email_code:
            error = 'no code send to this user'
        elif timezone.now() - email_code.created_at > timedelta(minutes=10):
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
    return redirect('verify-code',pk)
  
  
  
  
  
    
    
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username','').strip()
        password = request.POST.get('password','')
        error = None
        if not username or not password:
            error = 'all field are requared'
        else:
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


def password_reset(request):
    if request.method == "POST":
        email=request.POST.get('email','').strip()
        user = User.objects.filter(email__iexact=email,is_active=True).first()
        if not user:
            error = 'no user with this email'
            return render(request,'accounts/password_reset.html',{'error':error})
        else:
            send_code(user)
            return redirect('password-reset-confirm',user.pk)
        
    return render(request,'accounts/password_reset.html')
def password_reset_confirm(request,pk):
    user = get_object_or_404(User,pk=pk,is_active=True)
    email_code = user.codes.last()
    if request.method == "POST":
        error=None
        if not email_code:
            error = 'no code send to this user'
        elif timezone.now() - email_code.created_at > timedelta(minutes=10):
             error = 'the time for this code passed send code again'
        elif email_code.code != request.POST.get('code','').strip():
            error = 'wrong code'
        elif request.POST.get('password','') != request.POST.get('password2',''):
            error = 'passwords doest mutch'
        else:
            try:
                validate_password(request.POST.get('password',''))
            except:
                error = 'password is not strong enough'
        if error:
            return render(request,'accounts/password_reset_confirm.html',{'error':error,'pk':pk})
        user.set_password(request.POST.get('password',''))
        user.save()
        user.codes.all().delete()
        return redirect('login')
    return render(request,'accounts/password_reset_confirm.html',{'pk':pk})

@login_required
def profile(request):
    return render(request,'accounts/profile.html')

@login_required
def profileEdit(request):
    user = request.user

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=user)

    return render(request, 'accounts/profile-edit.html', {'form': form})


def teacher_detail(request, pk):
    teacher = get_object_or_404(User, pk=pk, is_active=True)
    courses = teacher.courses.filter(is_published=True).order_by('-created_at')

    students = 0
    for course in courses:
        students += course.enrollments.count()

    reviews = Review.objects.filter(course__in=courses).select_related('course', 'author').order_by('-created_at')
    ratings = [review.rating for review in reviews]
    rating = round(sum(ratings) / len(ratings), 1) if ratings else None

    return render(request, 'accounts/teacher_detail.html', {
        'teacher': teacher,
        'courses': courses,
        'students': students,
        'rating': rating,
        'reviews_count': len(ratings),
        'reviews': reviews[:5],
    })
