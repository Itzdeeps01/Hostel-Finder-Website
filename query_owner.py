import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from django.contrib.auth.models import User
from django.apps import apps
from django.db import connection

print("--- Searching for users with name Deepak ---")
for u in User.objects.filter(first_name__icontains='Deepak') | User.objects.filter(username__icontains='Deepak'):
    print(f"Username: {u.username}, Email: {u.email}, First Name: {u.first_name}, Last Name: {u.last_name}")

print("\n--- Listing custom User or Owner models ---")
for model in apps.get_models():
    if 'owner' in model.__name__.lower() or 'user' in model.__name__.lower():
        try:
            print(f"Model: {model.__name__}")
            for obj in model.objects.all()[:5]:
                try:
                    print(f"  {vars(obj)}")
                except:
                    print(f"  {obj}")
        except Exception as e:
            print(f"Error querying {model.__name__}: {e}")
