import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "HostelFinder.settings")
django.setup()

from hostel.models.user import User
from hostel.models.owner import Owner
from hostel.models.hostel import Hostel
from hostel.models.mess import Mess, MessMenu, MessSubscription, MessTransaction, CatererProposal
from datetime import date, timedelta

print("--- Testing Mess Management ---")

user = User.objects.first()
owner = Owner.objects.first()

if not user or not owner:
    print("No user or owner found.")
    exit()

hostel = Hostel.objects.filter(owner=owner).first()
if not hostel:
    print("No hostel found.")
    exit()

print("1. Creating Caterer Proposal")
CatererProposal.objects.create(
    hostel=hostel, caterer_name="Test Food Co",
    caterer_contact="1234567890", proposal_text="We offer the best meals!"
)
print("Proposal Created:", CatererProposal.objects.count())

print("2. Activating Mess for Hostel")
mess, _ = Mess.objects.get_or_create(hostel=hostel)
mess.is_active = True
mess.managed_by_caterer = True
mess.caterer_name = "Test Food Co"
mess.save()

print("3. Creating Menu Item")
MessMenu.objects.get_or_create(mess=mess, day_of_week='Monday', meal_type='Lunch', food_type='Veg', defaults={'items': 'Paneer, Dal, Roti'})

print("4. Creating User Subscription")
sub = MessSubscription.objects.create(
    user=user, mess=mess, plan_type='Monthly', food_preference='Veg',
    start_date=date.today(), end_date=date.today() + timedelta(days=30), total_amount=4000
)

print("5. Making Payment")
MessTransaction.objects.create(subscription=sub, transaction_id="TXN9999", amount=4000, status="Success")
sub.payment_status = "Success"
sub.status = "Active"
sub.save()

print("Tests completed successfully!")
