from django.db import models
from django.contrib.auth.models import User


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    Student_Id = models.CharField(max_length=50)
    email = models.EmailField(max_length=244)
    phone = models.CharField(max_length=10)
    room_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Complaint(models.Model):
    CATEGORY_CHOICES = [
        ("Electrical", "Electrical"),
        ("Water", "Water"),
        ("Cleaning", "Cleaning"),
        ("WiFi", "WiFi"),
        ("Furniture", "Furniture"),
        ("Other", "Other"),
    ]

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("In Progress", "In Progress"),
        ("Resolved", "Resolved"),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    title = models.CharField(max_length=250)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    room_number = models.CharField(max_length=20)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.subject or 'No subject'}"


class Notification(models.Model):
    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="notifications"
    )
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student.name} - {self.message}"


# Create your models here.
