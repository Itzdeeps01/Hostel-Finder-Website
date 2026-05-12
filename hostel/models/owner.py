from django.db import models

class Owner(models.Model):
    name = models.CharField(max_length=20)
    phone = models.CharField(max_length=15)
    email = models.EmailField(unique=True)
    password=models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name

    def register(self):
        self.save()
