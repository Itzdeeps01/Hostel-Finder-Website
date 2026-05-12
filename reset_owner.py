import os
import django
from django.contrib.auth.hashers import make_password

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from django.apps import apps
Owner = apps.get_model('hostel', 'Owner')

try:
    o = Owner.objects.get(email='deepakdorle@gmail.com')
    o.password = make_password('Deepak@123')
    o.save()
    print("Password successfully reset for 'deepakdorle@gmail.com' to 'Deepak@123'")
except Owner.DoesNotExist:
    print("Owner not found.")
except Exception as e:
    print(f"Error: {e}")
