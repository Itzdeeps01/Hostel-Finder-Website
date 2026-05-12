import os
import sys
import django
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from hostel.models.user import User as CustomUser
from hostel.models.owner import Owner
from django.contrib.auth.models import User as DjangoUser

target_email = 'chiuu@gmail.com'
new_password = 'Password123'
found = False

# Check in CustomUser (Tenant)
try:
    user = CustomUser.objects.get(email=target_email)
    user.password = make_password(new_password)
    user.save()
    print(f"Found in User (Tenant). Password reset to: {new_password}")
    found = True
except CustomUser.DoesNotExist:
    pass

# Check in Owner
try:
    owner = Owner.objects.get(email=target_email)
    owner.password = make_password(new_password)
    owner.save()
    print(f"Found in Owner. Password reset to: {new_password}")
    found = True
except Owner.DoesNotExist:
    pass

# Check in Django Admin Users
try:
    admin = DjangoUser.objects.get(email=target_email)
    admin.set_password(new_password)
    admin.save()
    print(f"Found in Django Superuser/Staff. Password reset to: {new_password}")
    found = True
except DjangoUser.DoesNotExist:
    pass

if not found:
    print(f"No account found with email: {target_email}")
