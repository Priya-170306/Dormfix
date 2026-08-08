from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Student, Complaint, ContactMessage, Notification
import re


def home(request):
    return render(request, "home.html")


def about(request):
    return render(request, "about.html")


def contact(request):
    return render(request, "contact.html")


def register(request):
    if request.method == "POST":
        full_name = request.POST.get("name", "").strip()
        username = request.POST.get("username", "").strip()
        student_id = request.POST.get("StudentId", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        room_number = request.POST.get("room_number", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not full_name or not username or not password:
            return render(
                request, "home.html", {"error": "Please fill in all required fields."}
            )

        if password != confirm_password:
            return render(request, "home.html", {"error": "Passwords do not match."})

        if len(password) < 8:
            return render(
                request,
                "home.html",
                {"error": "Password must be at least 8 characters long."},
            )

        if not re.search(r"[A-Z]", password):
            return render(
                request,
                "home.html",
                {"error": "Password must contain at least one uppercase letter."},
            )

        if not re.search(r"[a-z]", password):
            return render(
                request,
                "home.html",
                {"error": "Password must contain at least one lowercase letter."},
            )

        if not re.search(r"[0-9]", password):
            return render(
                request,
                "home.html",
                {"error": "Password must contain at least one number."},
            )

        if not re.match(r"^[6-9][0-9]{9}$", phone):
            return render(
                request,
                "home.html",
                {"error": "Please enter a valid 10-digit mobile number."},
            )

        if User.objects.filter(username=username).exists():
            return render(
                request, "home.html", {"error": "That username is already taken."}
            )
        if email and User.objects.filter(email=email).exists():
            return render(
                request,
                "home.html",
                {"error": "An account with this email already exists."},
            )

        user = User.objects.create_user(
            username=username, email=email, password=password
        )
        user.first_name = full_name
        user.is_staff = False
        user.save()

        Student.objects.create(
            user=user,
            name=full_name,
            Student_Id=student_id,
            email=email,
            phone=phone,
            room_number=room_number,
        )

        return redirect("login_student")

    return render(request, "home.html")


def login_admin(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            auth_login(request, user)
            return redirect("dashboard_admin")

        if user is None:
            error = "No account found with that username/password combination."
        else:
            error = "This account is not an admin account."

        return render(request, "login_admin.html", {"error": error})

    return render(request, "login_admin.html")


def login_student(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None and not user.is_staff:
            auth_login(request, user)
            return redirect("dashboard_student")

        if user is None:
            error = "No account found with that Username/Password combination."
        else:
            error = "This account is an admin account, please use Admin login."

        return render(request, "login_student.html", {"error": error})

    return render(request, "login_student.html")


def logout(request):
    auth_logout(request)
    return redirect("home")


@login_required
def dashboard_student(request):
    if request.user.is_staff:
        return redirect("dashboard_admin")
    student = Student.objects.filter(user=request.user).first()
    if student is None:
        messages.error(request, "No student profile found for this account.")
        return redirect("home")
    complaints = Complaint.objects.filter(student=student)

    context = {
        "complaints": complaints,
        "total_count": complaints.count(),
        "pending_count": complaints.filter(status="Pending").count(),
        "resolved_count": complaints.filter(status="Resolved").count(),
    }
    return render(request, "dashboard_student.html", context)


@login_required
def dashboard_admin(request):
    if not request.user.is_staff:
        return redirect("dashboard_student")

    complaints = Complaint.objects.select_related("student").all()
    messages = ContactMessage.objects.all()
    context = {
        "complaints": complaints,
        "total_count": complaints.count(),
        "pending_count": complaints.filter(status="Pending").count(),
        "progress_count": complaints.filter(status="In Progress").count(),
        "resolved_count": complaints.filter(status="Resolved").count(),
        "messages": messages,
    }

    return render(request, "dashboard_admin.html", context)


@login_required
def raise_complaint(request):
    student = Student.objects.filter(user=request.user).first()
    if student is None:
        messages.error(
            request, "Please log in with a valid student account to raise a complaint."
        )
        return redirect("login_student")

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        category = request.POST.get("category", "").strip()
        room_number = request.POST.get("room_number", "").strip()
        description = request.POST.get("description", "").strip()

        if not title or not category or not description:
            return render(
                request,
                "raise_complaint.html",
                {"error": "Please fill in all required fields."},
            )

        Complaint.objects.create(
            student=student,
            title=title,
            category=category,
            room_number=room_number,
            description=description,
        )
        messages.success(request, "Complaint submitted successfully.")
        return redirect("my_complaints")

    return render(request, "raise_complaint.html")


@login_required
def my_complaints(request):
    student = get_object_or_404(Student, user=request.user)
    complaints = Complaint.objects.filter(student=student)
    return render(request, "my_complaints.html", {"complaints": complaints})


@login_required
def complaint_detail(request, pk):
    student = get_object_or_404(Student, user=request.user)
    complaint = get_object_or_404(Complaint, pk=pk, student=student)
    return render(request, "complaint.html", {"complaint": complaint})


@login_required
def complaint_edit(request, pk):
    student = get_object_or_404(Student, user=request.user)
    complaint = get_object_or_404(Complaint, pk=pk, student=student)

    if request.method == "POST":
        complaint.title = request.POST.get("title", complaint.title).strip()
        complaint.category = request.POST.get("category", complaint.category).strip()
        complaint.room_number = request.POST.get(
            "room_number", complaint.room_number
        ).strip()
        complaint.description = request.POST.get(
            "description", complaint.description
        ).strip()
        complaint.save()
        messages.success(request, "Complaint updated.")
        return redirect("my_complaints")

    return render(request, "complaint_edit.html", {"complaint": complaint})


@login_required
def complaint_delete(request, pk):
    student = get_object_or_404(Student, user=request.user)
    complaint = get_object_or_404(Complaint, pk=pk, student=student)

    if request.method == "POST":
        complaint.delete()
        messages.success(request, "Complaint deleted.")
        return redirect("my_complaints")

    return render(request, "complaint_delete.html", {"complaint": complaint})


@login_required
def update_status(request, pk):
    if not request.user.is_staff:
        return redirect("dashboard_student")

    complaint = get_object_or_404(Complaint, pk=pk)

    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in ["Pending", "In Progress", "Resolved"]:
            complaint.status = new_status
            complaint.save()

    return redirect("dashboard_admin")


@login_required
def profile(request):
    student = Student.objects.filter(user=request.user).first()

    if request.method == "POST" and student:
        student.name = request.POST.get("name", student.name).strip()
        student.phone = request.POST.get("phone", student.phone).strip()
        student.room_number = request.POST.get(
            "room_number", student.room_number
        ).strip()
        student.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")

    return render(request, "profile.html", {"student": student})


def contact(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        subject = request.POST.get("subject", "").strip()
        message = request.POST.get("message", "").strip()

        if not name or not email or not message:
            return render(
                request,
                "contact.html",
                {"error": "Please fill in all required fields."},
            )

        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message,
        )
        return render(
            request,
            "contact.html",
            {"success": "Your message has been sent. We'll get back to you soon."},
        )

    return render(request, "contact.html")


@login_required
def contact_messages(request):
    if not request.user.is_staff:
        return redirect("dashboard_student")

    messages_list = ContactMessage.objects.all()
    return render(request, "contact_messages.html", {"messages_list": messages_list})


@login_required
def notifications_list(request):
    student = get_object_or_404(Student, user=request.user)
    notifications = student.notifications.all()[:10]
    unread_count = student.notifications.filter(is_read=False).count()
    return render(
        request,
        "notifications_dropdown.html",
        {
            "notifications": notifications,
            "unread_count": unread_count,
        },
    )


@login_required
def mark_notification_read(request, pk):
    student = get_object_or_404(Student, user=request.user)
    notification = get_object_or_404(Notification, pk=pk, student=student)
    notification.is_read = True
    notification.save()
    return redirect("dashboard_student")


@login_required
def update_status(request, pk):
    if not request.user.is_staff:
        return redirect("dashboard_student")

    complaint = get_object_or_404(Complaint, pk=pk)

    if request.method == "POST":
        new_status = request.POST.get("status")
        if (
            new_status in ["Pending", "In Progress", "Resolved"]
            and new_status != complaint.status
        ):
            complaint.status = new_status
            complaint.save()
            Notification.objects.create(
                student=complaint.student,
                complaint=complaint,
                message=f"Your complaint '{complaint.title}' is now {new_status}.",
            )

    return redirect("dashboard_admin")


@login_required
def complaint_delete(request, pk):
    if request.user.is_staff:
        complaint = get_object_or_404(Complaint, pk=pk)
    else:
        student = get_object_or_404(Student, user=request.user)
        complaint = get_object_or_404(Complaint, pk=pk, student=student)

    if request.method == "POST":
        complaint.delete()
        messages.success(request, "Complaint deleted.")
        if request.user.is_staff:
            return redirect("dashboard_admin")
        return redirect("my_complaints")

    return render(request, "complaint_delete.html", {"complaint": complaint})


@login_required
def contact_message_delete(request, pk):
    if not request.user.is_staff:
        return redirect("dashboard_student")

    message = get_object_or_404(ContactMessage, pk=pk)

    if request.method == "POST":
        message.delete()
        messages.success(request, "Message deleted.")

    return redirect("dashboard_admin")


# Create your views here.
