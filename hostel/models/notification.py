from django.db import models
from .user import User
from .owner import Owner
import datetime

class Notification(models.Model):
    TYPE_CHOICES = (
        ('Fees Paid', 'Fees Paid'),
        ('Installment Paid', 'Installment Paid'),
        ('Fees Not Paid', 'Fees Not Paid'),
        ('System', 'System'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default='System')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification ({self.notification_type}) - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
