import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from django.contrib.auth.models import User
from django.apps import apps

with open('db_output.txt', 'w') as f:
    f.write("=== User Details ===\n")
    for u in User.objects.all():
        f.write(f"User: {u.username}, First: {u.first_name}, Last: {u.last_name}, Superuser: {u.is_superuser}\n")

    try:
        Owner = apps.get_model('hostel', 'Owner')
        f.write("\n=== Owner Details ===\n")
        cnt = 0
        for o in Owner.objects.all():
            cnt += 1
            f.write(f"Owner {cnt}: ")
            for field in o._meta.fields:
                val = getattr(o, field.name)
                f.write(f"{field.name}={val}, ")
            f.write("\n")
    except Exception as e:
        f.write(f"\nError querying Owner: {e}\n")
