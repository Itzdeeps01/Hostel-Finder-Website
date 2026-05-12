from django.db import models
from .user import User
from .hostel import Hostel

class Meeting(models.Model):
    STATUS_CHOICES = (
        ('Scheduled', 'Scheduled'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='meetings')
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='meetings')
    date_time = models.DateTimeField()
    purpose = models.CharField(max_length=200, default='Visit')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Meeting at {self.hostel.name} on {self.date_time.strftime('%Y-%m-%d %H:%M')}"
