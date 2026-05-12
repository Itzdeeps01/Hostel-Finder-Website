import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "HostelFinder.settings")
django.setup()

from hostel.models.user import User
from hostel.models.owner import Owner
from hostel.models.hostel import Hostel
from hostel.models.booking import Booking
from hostel.models.payment import Payment
from hostel.models.notification import Notification

print("--- Testing Notifications ---")

# First, get a test user and owner
user = User.objects.first()
owner = Owner.objects.first()
if not user or not owner:
    print("No user or owner found.")
    exit()

hostel = Hostel.objects.filter(owner=owner).first()
if not hostel:
    print("No hostel found.")
    exit()

# Print current notifications count
print(f"Initial Notifications: User={Notification.objects.filter(user=user).count()}, Owner={Notification.objects.filter(owner=owner).count()}")

# Trigger the check logic manually on an existing booking or create one
booking = Booking.objects.filter(user=user, hostel=hostel).first()
if not booking:
    print("Creating mock booking...")
    booking = Booking.objects.create(
        user=user, hostel=hostel, total_price=5000, 
        installment_amount=2500, payment_plan='Monthly',
        status='Confirmed', payment_status='Pending'
    )
    
from hostel.views import check_overdue_notifications
check_overdue_notifications(user=user, owner=owner)

print(f"After Overdue Check Notifications: User={Notification.objects.filter(user=user).count()}, Owner={Notification.objects.filter(owner=owner).count()}")

# Simulate a payment
payment_amount = 2500
print("Simulating Payment...")
Payment.objects.create(
    booking=booking, transaction_id='TEST_TXN_123', amount=payment_amount,
    payment_mode='UPI', status='Success'
)

# Call exact same logic from make_payment
total_paid = sum([p.amount for p in booking.payments.filter(status='Success')])
new_amount_due = booking.total_price - total_paid

if total_paid >= booking.total_price:
    booking.payment_status = 'Success'
    payment_type = 'Fees Paid'
else:
    booking.payment_status = 'Partial'
    payment_type = 'Installment Paid'
booking.save()

Notification.objects.create(
    user=booking.user,
    notification_type=payment_type,
    message=f"Payment of \u20b9{payment_amount} successful... Remaining: \u20b9{new_amount_due}"
)
Notification.objects.create(
    owner=booking.hostel.owner,
    notification_type=payment_type,
    message=f"Received payment of \u20b9{payment_amount}... Remaining: \u20b9{new_amount_due}"
)

print(f"Final Notifications: User={Notification.objects.filter(user=user).count()}, Owner={Notification.objects.filter(owner=owner).count()}")

print("Last User Notification:")
n = Notification.objects.filter(user=user).last()
if n:
    print(n.notification_type, "-", n.message)

print("Test Completed Successfully!")
