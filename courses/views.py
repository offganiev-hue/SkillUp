from django.http import Http404
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import *
from .models import *

# Create your views here.
def home(request):
    courses = Course.objects.filter(is_published=True).order_by('-created_at')
    return render(request,'courses/home.html',{'courses':courses})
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

def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    lessons = course.lessons.order_by('number')
    if not course.is_published and course.teacher != request.user:
        raise Http404("Course not found")
    course.views += 1
    course.save()
    is_enrolled = request.user.is_authenticated and course.enrollments.filter(user=request.user).exists()
    return render(request, 'courses/course_detail.html', {'course': course, 'lessons': lessons, 'is_enrolled': is_enrolled})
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
            if Lesson.objects.filter(course=course, number=number).exclude(pk=lesson.pk).exists():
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

    done_ids = list(request.user.completed_lessons.filter(lesson__course=course).values_list('lesson_id', flat=True))
    previous = course.lessons.filter(number__lt=lesson.number).order_by('-number').first()
    next_lesson = course.lessons.filter(number__gt=lesson.number).order_by('number').first()
    return render(request, 'courses/lesson_detail.html', {'lesson': lesson,'course': course,'lessons': course.lessons.order_by('number'),'is_enrolled': is_enrolled,'is_done': lesson.pk in done_ids,'done_ids': done_ids,'previous': previous,'next_lesson': next_lesson,})

@login_required
def my_courses(request):
    courses = Course.objects.filter(teacher=request.user).order_by('-created_at')
    return render(request, 'courses/my_courses.html', {'courses': courses})
  