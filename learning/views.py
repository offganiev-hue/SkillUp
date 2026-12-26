from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from courses.models import Course,Lesson
from .models import Enrollment,CompletedLesson


@login_required
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk, is_published=True)
    is_enrolled = course.enrollments.filter(user=request.user).exists()
    if request.method == 'POST' and course.teacher != request.user and not is_enrolled:
        Enrollment.objects.create(user=request.user, course=course)
        first_lesson = course.lessons.order_by('number').first()
        if first_lesson:
            return redirect('lesson-detail', pk=first_lesson.pk)
    return redirect('course-detail', pk=course.pk)


@login_required
def lesson_done(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    is_enrolled = lesson.course.enrollments.filter(user=request.user).exists()
    if request.method == 'POST' and is_enrolled:
        done = CompletedLesson.objects.filter(user=request.user, lesson=lesson).first()
        if done:
            done.delete()
        else:
            CompletedLesson.objects.create(user=request.user, lesson=lesson)
    return redirect('lesson-detail', pk=lesson.pk)


@login_required
def my_learning(request):
    enrollments = request.user.enrollments.select_related('course').order_by('-created_at')

    for e in enrollments:
        e.total = e.course.lessons.count()
        e.done = request.user.completed_lessons.filter(lesson__course=e.course).count()
        e.percent = e.done * 100 // e.total if e.total else 0

    return render(request, 'learning/my_learning.html', {'enrollments': enrollments})
    
    