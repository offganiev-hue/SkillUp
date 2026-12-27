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
from django.db.models import Count, Avg
# Create your views here.


def send_code(user):#фунуксия барои фиристодани код дар почта 
    code = str(secrets.randbelow(900000)+100000) # ин барои генерат кардани код хаст ки бо secrets кодро амн мекунад 
    EmailCode.objects.create(code=code,user=user) # дар инчо кодро дар модел захира мекунем 
    send_mail(
        subject='SkillUp: Email confirmation',
        message=f'here your code to  confirmation your email {code}',
        from_email=None,
        recipient_list=[user.email]
    ) # ин ба почтаи корбар фиристода мешавад 
    
def register_view(request): # ин фунуксия барои сабти корбар хаст 
    if request.method == 'POST': # вакте да форм кнопкара клик мекунад и шарт кор мекна
        username = request.POST.get('username','').strip()
        email = request.POST.get('email','')
        password = request.POST.get('password','')
        password2 = request.POST.get('password2','')
        error = None # як веребели холи барои хатохоро да друнш гира
        if not username or not email or not password: # шарт барои холи фиристодани ягон инпут 
            error = 'all field are requared'
        elif password!=password2: # баробар набошанд паролхо 
            error = 'password doest mutch'
        else: 
            not_confirmed = User.objects.filter(is_active=False,last_login=None) # вакте регистиятсия мегава мегира хамаи корбарои ки бади регистиятсия верификатсия накардан 
            not_confirmed.filter(username=username).delete() # да инча одаме ки регистиятса карда ва верификатсия накрд мегира удалитш мекна
            not_confirmed.filter(email=email).delete()  # да чи почтара удалит мекуна
            try: # да инча боашд месанчем ки пароли кин мондайё ё не 
                validate_password(password)
            except: # агар намонд хато метия ва да экран нишонш метия через велеёбели сохтагим 
                error = 'password is not strong enough'
            if User.objects.filter(username=username).exists(): # да ича месанча агар инхели усер хаст  хато метия
                error = 'this username alredy teket'
            elif User.objects.filter(email=email).exists(): # да ича бошад почта ра мега вечед дора ё не хато метия
                error = 'this email alredy teket'

        if error: # мебина агар ягон хатои боло шд мегира корбара ба хаму сахифа бо рои мекна неки кати хатои то хатоша ислох кна 
            return render(request,'accounts/register.html',{'error':error,'username':username,'email':email})
            
        user = User.objects.create_user(username=username,email=email,password=password2,is_active=False) # ва агар хамачиз тугури бошад корбара дабавит мекна неки is active ра фолс мекна барои акаунтша ферифи кна
        send_code(user) # ва бади дабавит як код да почта мерава 
        return redirect('verify-code',user.pk) # бад мегира ба сахифаи верификатсия бо pk усер роиш мекна 
    return render(request,'accounts/register.html') # ича боша вакте усер ба регистиятсия медроя файли html нишонш метия 

def verify_email(request,pk): # фунуксия верификатсия бади регистиятсия меояд 
    user  = get_object_or_404(User,pk=pk,is_active=False,last_login=None) # ича усера пегира кати pk ва агар усера is active true боша ё логинш ягончи бошад 404 мешава
    email_code = user.codes.last() # ай модел охирон кодеки роикадагира мегира 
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
    
    return render(request,'accounts/verify.html',{'pk':pk}) # вакте усер ба сахифаи верификатсия медроя файли html нишонш метия ва pk усера мегира барои верификатсия
    
  
def resend_code(request,pk): # ин фунуксия барои якбори дигар кода рои мекна ба акаунтш 
    user  = get_object_or_404(User,pk=pk,is_active=False,last_login=None)
    if request.method == "POST":
        send_code(user) # ва фунуксияи болора файрод мекна бо хамукоро мешавад якбори дига 
    return redirect('verify-code',pk)
  
  
  
  
  
    
    
def login_view(request):# ин фунуксия барои логин хаст
    if request.method == 'POST':
        username = request.POST.get('username','').strip()
        password = request.POST.get('password','')
        error = None 
        if not username or not password:
            error = 'all field are requared'
        else:
            user = authenticate(request,username=username,password=password) # месанчаки усера ва парол дугри хаст ё не барои он истифода мешавад ки кода хеш мекна ва якта да файли бекенд нависондагийм колша ки ду чиз мешавад почта ё усернаме яктша кабул мекунад 
            if not user:
                error = 'username or password wrong'
            else:
                login(request,user=user)
                return redirect('home')
        if error:
            
            return render(request,'accounts/login.html',{'error':error  ,'username':username})
        
    return render(request,'accounts/login.html')
    
    
def logout_view(request):  # ин фунуксия барои логоут кардан хаст
    if request.method == "POST":
        logout(request)
        
    return redirect('login')


def password_reset(request): # ин фунуксия барои ресет кардани парол хаст агар фаромуш карди чмайла мегира 
    if request.method == "POST":
        email=request.POST.get('email','').strip()
        user = User.objects.filter(email=email,is_active=True).first() # мерава хуму усера мегира ки почта ва is active true боша ва охирон усера мегира
        if not user:
            error = 'no user with this email'
            return render(request,'accounts/password_reset.html',{'error':error})
        else:
            send_code(user) # агар хама чиз дуруст бошад кодро меки ранги акаунта верификатсия мекарди неки барои парол хастай и даф
            return redirect('password-reset-confirm',user.pk)
        
    return render(request,'accounts/password_reset.html')



def password_reset_confirm(request,pk): # фунуксия барои конфирм кардани ресет хаст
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
        return redirect('login')
    return render(request,'accounts/password_reset_confirm.html',{'pk':pk})

@login_required
def profile(request): # ба сахифаи профил роиш мекна 
    return render(request,'accounts/profile.html')

@login_required
def profileEdit(request):# ин фунуксия  профила едит мекунад инро бо форм сохта шудааст ки ба мо кобилияти инро медихад ки бе коди html дар худи бекенд чи малумотро пур кунад 
    user = request.user

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=user) # ин як клас хасти ки 
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=user)

    return render(request, 'accounts/profile-edit.html', {'form': form})


def teacher_detail(request, pk): # малумот устод курси сохтахояшро нишон медихад ва стедентхояшро 
    teacher = get_object_or_404(User, pk=pk, is_active=True)
    courses = teacher.courses.filter(is_published=True).order_by('-created_at')

    students = 0
    for c in courses: 
        students += c.enrollments.count()

    reviews = Review.objects.filter(course__teacher=teacher, course__is_published=True).select_related('course', 'author').order_by('-created_at')
    stats = reviews.aggregate(count=Count('id'), avg_rating=Avg('rating'))

    return render(request, 'accounts/teacher_detail.html', {'teacher': teacher,'courses': courses,'students': students,'rating': stats['avg_rating'],'reviews_count': stats['count'],'reviews': reviews[:5],}) # вакте корбар ба сахифа даромад бояд ин кадар чи фиристода шавад ба сахифаи устод
