import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from django.contrib.auth.models import User
from django.apps import apps

print("=== User Details ===")
found_deepak = False
for u in User.objects.all():
    if 'deepak' in u.username.lower() or 'deepak' in u.first_name.lower():
        found_deepak = True
        u.set_password('Deepak@123')
        u.save()
        print(f"User: {u.username}, First: {u.first_name}, Last: {u.last_name}")
        print("Password reset to: Deepak@123")

if not found_deepak:
    print("Could not find any user with 'deepak' in username or first name.")
    print("Listing all usernames instead:")
    for u in User.objects.all():
        print(f" - {u.username} (First: {u.first_name}, Last: {u.last_name})")

try:
    Owner = apps.get_model('hostel', 'Owner')
    print("\n=== Owner Details ===")
    for o in Owner.objects.all():
        print(f"Owner user_id: {o.user_id}")
        if hasattr(o, 'user') and o.user:
            print(f"   -> Username: {o.user.username}, First: {o.user.first_name}, Last: {o.user.last_name}")
except Exception as e:
    print(f"Error querying Owner: {e}")
