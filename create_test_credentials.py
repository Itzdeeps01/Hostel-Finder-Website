import os
import django
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from hostel.models.user import User as CustomUser
from hostel.models.owner import Owner
from django.contrib.auth.models import User as DjangoUser

print("=== Setting up Test Credentials ===")

# Setup Django Admin (Superuser)
try:
    admin, created = DjangoUser.objects.get_or_create(username='admin', email='admin@example.com')
    admin.set_password('admin123')
    admin.is_superuser = True
    admin.is_staff = True
    admin.save()
    print("Admin: email/username -> admin (or admin@example.com) / password -> admin123")
except Exception as e:
    print(f"Error setting up admin: {e}")

# Setup Owner
try:
    owner, created = Owner.objects.get_or_create(email='owner@example.com', defaults={
        'name': 'Test Owner', 
        'phone': '1234567890'
    })
    owner.password = make_password('owner123')
    owner.save()
    print("Owner (Hostel Admin): email -> owner@example.com / password -> owner123")
except Exception as e:
    print(f"Error setting up owner: {e}")

# Setup Normal User
try:
    user, created = CustomUser.objects.get_or_create(email='user@example.com', defaults={
        'username': 'testuser'
    })
    user.password = make_password('user123')
    user.save()
    print("User (Tenant): email -> user@example.com / password -> user123")
except Exception as e:
    print(f"Error setting up user: {e}")

print("===================================")
