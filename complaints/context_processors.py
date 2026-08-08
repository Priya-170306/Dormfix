from .models import Student


def notifications(request):
    if request.user.is_authenticated and not request.user.is_staff:
        student = Student.objects.filter(user=request.user).first()
        if student:
            return {
                "nav_notifications": student.notifications.all()[:10],
                "nav_unread_count": student.notifications.filter(is_read=False).count(),
            }
    return {"nav_notifications": [], "nav_unread_count": 0}
