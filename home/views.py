
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import HttpResponse
from openpyxl import Workbook

from .models import Student, Course
from .forms import StudentForm, CourseForm, RegisterForm


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(request, "home/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, "home/login.html", {"form": form})


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")
    return redirect("dashboard")


@login_required
def dashboard(request):
    total_students = Student.objects.count()
    total_courses = Course.objects.count()

    recent_students = Student.objects.select_related(
        "course"
    ).order_by("-created_at")[:5]

    course_stats = Course.objects.annotate(
        student_count=Count("students")
    ).order_by("-student_count")

    context = {
        "total_students": total_students,
        "total_courses": total_courses,
        "recent_students": recent_students,
        "course_stats": course_stats,
    }

    return render(request, "home/dashboard.html", context)




@login_required
def student_list(request):
    query = request.GET.get("q", "")

    students = Student.objects.select_related(
        "course"
    ).order_by("-id")

    if query:
        students = students.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query) |
            Q(course__name__icontains=query)
        )

    paginator = Paginator(students, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "home/student_list.html", {
        "page_obj": page_obj,
        "students": page_obj,
        "query": query,
    })



@login_required
def student_create(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, "Student added successfully.")
            return redirect("student_list")
    else:
        form = StudentForm()

    return render(request, "home/student_form.html", {
        "form": form,
        "heading": "Add Student",
    })


@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)

    return render(request, "home/student_detail.html", {
        "student": student,
    })


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":
        form = StudentForm(
            request.POST,
            request.FILES,
            instance=student
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Student updated successfully.")
            return redirect("student_list")
    else:
        form = StudentForm(instance=student)

    return render(request, "home/student_form.html", {
        "form": form,
        "heading": "Update Student",
        "student": student,
    })


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":
        student.delete()
        messages.success(request, "Student deleted successfully.")
        return redirect("student_list")

    return render(request, "home/student_confirm_delete.html", {
        "student": student,
    })


@login_required
def course_list(request):
    query = request.GET.get("q", "")

    courses = Course.objects.annotate(
        student_count=Count("students")
    ).order_by("-id")

    if query:
        courses = courses.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    return render(request, "home/course_list.html", {
        "courses": courses,
        "query": query,
    })


@login_required
def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Course added successfully.")
            return redirect("course_list")
    else:
        form = CourseForm()

    return render(request, "home/course_form.html", {
        "form": form,
        "heading": "Add Course",
    })


@login_required
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)

        if form.is_valid():
            form.save()
            messages.success(request, "Course updated successfully.")
            return redirect("course_list")
    else:
        form = CourseForm(instance=course)

    return render(request, "home/course_form.html", {
        "form": form,
        "heading": "Update Course",
    })


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)

    if request.method == "POST":
        course.delete()
        messages.success(request, "Course deleted successfully.")
        return redirect("course_list")

    return render(request, "home/course_confirm_delete.html", {
        "course": course,
    })


@login_required
def export_students(request):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Students"

    sheet.append([
        "ID",
        "Name",
        "Email",
        "Age",
        "Phone",
        "Course",
    ])

    students = Student.objects.select_related("course").all()

    for student in students:
        sheet.append([
            student.id,
            student.name,
            student.email,
            student.age,
            student.phone,
            student.course.name if student.course else "Not assigned",
        ])

    for column in sheet.columns:
        max_length = max(
            len(str(cell.value or "")) for cell in column
        )
        sheet.column_dimensions[
            column[0].column_letter
        ].width = max_length + 3

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response["Content-Disposition"] = (
        'attachment; filename="students.xlsx"'
    )

    workbook.save(response)

    return response
