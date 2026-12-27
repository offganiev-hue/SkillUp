from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import *
from .models import *

# Create your views here.
def home(request):# фунуксияи асоси  дар ин фунуксия хам home нишон медихад ва дар инчо filter мекуни 

    courses = Course.objects.filter(is_published=True).select_related('category', 'teacher')

    q = request.GET.get('q', '').strip()
    if q:
        courses = courses.filter(title__icontains=q)

    category = request.GET.get('category', '')
    if category.isdigit():
        courses = courses.filter(category_id=category)

    level = request.GET.get('level', '')
    if level:
        courses = courses.filter(level=level)

    if request.GET.get('free'):
        courses = courses.filter(price=0)

    max_price = request.GET.get('max_price', '')
    if max_price.isdigit():
        courses = courses.filter(price__lte=max_price)

    if request.GET.get('sort') == 'cheap':
        courses = courses.order_by('price')
    else:
        courses = courses.order_by('-created_at')

    return render(request, 'courses/home.html', {'courses': courses,'categories': Category.objects.all()})
@login_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST,request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            return redirect('course-detail', pk=course.pk)
    else:
        form = CourseForm()
    return render(request,'courses/course_create.html',{'form':form})

def course_detail(request, pk): # ин фунуксияи малумоти курсро нишон медихад  
    course = get_object_or_404(Course, pk=pk)
    if course.teacher != request.user:
        course = get_object_or_404(Course, pk=pk, is_published=True)
    lessons = course.lessons.order_by('number')
    course.views += 1
    course.save()
    is_enrolled = request.user.is_authenticated and course.enrollments.filter(user=request.user).exists()
    reviews = course.reviews.select_related('author').order_by('-created_at')
    can_review = is_enrolled and not course.reviews.filter(author=request.user).exists()
    return render(request, 'courses/course_detail.html', 
                  {'course': course,'lessons': lessons,'is_enrolled': is_enrolled,'reviews': reviews,'can_review': can_review,'review_form': ReviewForm(),})
@login_required
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk, teacher=request.user)
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            return redirect('course-detail', pk=course.pk)
    else:   
        form = CourseForm(instance=course)
    return render(request, 'courses/course_create.html', {'form': form, 'course': course})


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, teacher=request.user)
    if request.method == 'POST':
        course.delete()
        return redirect('home')
    return render(request, 'courses/course_delete.html', {'course': course})


@login_required
def lesson_create(request, pk):
    course = get_object_or_404(Course, pk=pk, teacher=request.user)
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            number = form.cleaned_data['number']
            if Lesson.objects.filter(course=course, number=number).exists():
                form.add_error('number', 'This number is already used')
            else:
                lesson = form.save(commit=False)
                lesson.course = course
                lesson.save()
                return redirect('course-detail', pk=course.pk)
    else:
        form = LessonForm()
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})
    
    
@login_required
def course_publish(request, pk):
    course = get_object_or_404(Course, pk=pk, teacher=request.user)
    if request.method == 'POST':
        if not course.is_published and not course.lessons.exists():
            return render(request, 'courses/course_detail.html', {'course': course,'lessons': course.lessons.order_by('number'),'error': 'Cannot publish a course without lessons.'})
        course.is_published = not course.is_published
        course.save()
        return redirect('course-detail', pk=course.pk)
    return redirect('course-detail', pk=course.pk)

@login_required
def lesson_update(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk, course__teacher=request.user)
    course = lesson.course
    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            number = form.cleaned_data['number']
            same = Lesson.objects.filter(course=course, number=number).first()
            if same and same != lesson:
                form.add_error('number', 'This number is already used')
            else:
                form.save()
                return redirect('course-detail', pk=course.pk)
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})
    
    
@login_required
def lesson_delete(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk, course__teacher=request.user)
    course = lesson.course
    if request.method == 'POST':
        lesson.delete()
        return redirect('course-detail', pk=course.pk)
    return render(request, 'courses/lesson_delete.html', {'lesson': lesson, 'course': course})


@login_required
def lesson_detail(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    course = lesson.course
    is_enrolled = course.enrollments.filter(user=request.user).exists()
    if course.teacher != request.user and not is_enrolled:
        return redirect('course-detail', pk=course.pk)

    done_ids = []
    for completed in request.user.completed_lessons.filter(lesson__course=course):
        done_ids.append(completed.lesson_id)

    previous = course.lessons.filter(number__lt=lesson.number).order_by('-number').first()
    next_lesson = course.lessons.filter(number__gt=lesson.number).order_by('number').first()
    return render(request, 'courses/lesson_detail.html', {'lesson': lesson,'course': course,'lessons': course.lessons.order_by('number'),'is_enrolled': is_enrolled,'is_done': lesson.pk in done_ids,'done_ids': done_ids,'previous': previous,'next_lesson': next_lesson,})

@login_required
def my_courses(request):
    courses = Course.objects.filter(teacher=request.user).order_by('-created_at')
    return render(request, 'courses/my_courses.html', {'courses': courses})


def categories(request):
    categories = Category.objects.order_by('name')
    for c in categories:
        c.total = c.courses.filter(is_published=True).count()
    return render(request, 'courses/categories.html', {'categories': categories})


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    courses = category.courses.filter(is_published=True).order_by('-created_at')
    return render(request, 'courses/category_detail.html', {'category': category, 'courses': courses})


@login_required
def review_create(request, pk):
    course = get_object_or_404(Course, pk=pk)
    is_enrolled = course.enrollments.filter(user=request.user).exists()
    already = course.reviews.filter(author=request.user).exists()
    if request.method == 'POST' and course.teacher != request.user and is_enrolled and not already:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.course = course
            review.save()
    return redirect('course-detail', pk=course.pk)


@login_required
def review_delete(request, pk):
    review = get_object_or_404(Review, pk=pk, author=request.user)
    course = review.course
    if request.method == 'POST':
        review.delete()
    return redirect('course-detail', pk=course.pk)
