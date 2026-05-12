from django.db import models

class LoginDetail(models.Model):
    email_or_username = models.CharField(max_length=255)
    role = models.CharField(max_length=50) # 'User', 'Owner', 'Admin'
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, default="Success")

    def __str__(self):
        return f"{self.email_or_username} - {self.role} - {self.status}"
