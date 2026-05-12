from django.db import models

class User(models.Model):
    username=models.CharField(max_length=50)
    email=models.EmailField()
    password=models.CharField(max_length=500)

    def register(self):
        self.save()
    def __str__(self):
        return  self.username

    def isExist(self, user=None):
        if user.objects.filter(email=self.email):
            return True

        return False

    @staticmethod
    def get_userby_email(email):
        try:
            return User.objects.get(email= email)
        except:
            return False
