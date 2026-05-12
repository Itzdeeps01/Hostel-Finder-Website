from django.db import models

class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100, default="Team Member")
    phone = models.CharField(max_length=20)
    whatsapp_link = models.URLField(blank=True, null=True)
    instagram_handle = models.CharField(max_length=50, blank=True, null=True)
    instagram_link = models.URLField(blank=True, null=True)
    
    def __str__(self):
        return self.name
