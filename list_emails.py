import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from hostel.models.user import User as CustomUser
from hostel.models.owner import Owner
from django.contrib.auth.models import User as DjangoUser

print("Users (Tenants):", [u.email for u in CustomUser.objects.all()])
print("Owners:", [o.email for o in Owner.objects.all()])
print("Admins:", [a.email for a in DjangoUser.objects.all()])
