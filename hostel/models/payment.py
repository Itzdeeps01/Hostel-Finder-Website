from django.db import models
from .booking import Booking
import datetime

class Payment(models.Model):
    STATUS_CHOICES = (
        ('Initiated', 'Initiated'),
        ('Success', 'Success'),
        ('Failed', 'Failed'),
    )
    
    MODE_CHOICES = (
        ('UPI', 'UPI'),
        ('Card', 'Card'),
        ('Cash', 'Cash'),
    )

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
    transaction_id = models.CharField(max_length=100)
    amount = models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)
    payment_mode = models.CharField(max_length=10, choices=MODE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Initiated')

    def __str__(self):
        return f"Payment {self.transaction_id} for Booking {self.booking.id}"
