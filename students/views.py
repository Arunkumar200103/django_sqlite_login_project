from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Student


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")

    return render(request, "students/login.html")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created successfully.")
        return redirect("dashboard")
    return render(request, "students/register.html", {"form": form})


@login_required
def dashboard(request):
    students = Student.objects.order_by("name")
    return render(request, "students/dashboard.html", {"students": students})


@login_required
def student_create(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        department = request.POST.get("department", "").strip()
        if name and email and department:
            try:
                Student.objects.create(name=name, email=email, department=department)
                messages.success(request, "Student added.")
                return redirect("dashboard")
            except Exception:
                messages.error(request, "Could not add student. Check whether email already exists.")
        else:
            messages.error(request, "Please fill all fields.")
    return render(request, "students/student_form.html", {"page_title": "Add Student"})


@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        department = request.POST.get("department", "").strip()
        if name and email and department:
            student.name = name
            student.email = email
            student.department = department
            try:
                student.save()
                messages.success(request, "Student updated.")
                return redirect("dashboard")
            except Exception:
                messages.error(request, "Could not update. Email may already be in use.")
        else:
            messages.error(request, "Please fill all fields.")
    return render(request, "students/student_form.html", {
        "page_title": "Edit Student", "student": student
    })


@login_required
@require_POST
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    messages.success(request, "Student deleted.")
    return redirect("dashboard")


@login_required
def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")
    return render(request, "students/logout_confirm.html")
