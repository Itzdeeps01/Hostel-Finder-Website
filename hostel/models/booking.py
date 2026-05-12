from .user import User
from .hostel import Hostel
from django.db import models
import datetime

class Booking(models.Model):
    STATUS_CHOICES = (
        ('Pending Approval', 'Pending Approval'),
        ('Approved', 'Approved'),
        ('Confirmed', 'Confirmed'),
        ('Rejected', 'Rejected'),
        ('Cancelled', 'Cancelled'),
        ('Evicted', 'Evicted'),
    )

    PAYMENT_PLAN_CHOICES = (
        ('Full', 'Full Payment (Regular)'),
        ('6-Months', '6-Months Installments (+5%)'),
        ('3-Months', '3-Months Installments (+10%)'),
        ('Monthly', 'Monthly Installments (+12%)'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE)
    room = models.ForeignKey('Room', on_delete=models.SET_NULL, null=True, blank=True)
    check_in_date = models.DateField(default=datetime.date.today)
    check_out_date = models.DateField(default=datetime.date.today)
    total_price = models.IntegerField(default=0)
    includes_monthly_mess = models.BooleanField(default=False)
    mess_fee_total = models.IntegerField(default=0)
    payment_plan = models.CharField(max_length=20, choices=PAYMENT_PLAN_CHOICES, default='Full')
    installment_amount = models.IntegerField(default=0)
    payment_status = models.CharField(max_length=20, default='Pending')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending Approval')
    eviction_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking {self.id} by {self.user.username}"
