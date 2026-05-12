from django.db import models
from .hostel import Hostel
from .user import User
import datetime

class Mess(models.Model):
    hostel = models.OneToOneField(Hostel, on_delete=models.CASCADE, related_name='mess')
    is_active = models.BooleanField(default=False)
    breakfast_time = models.CharField(max_length=50, default="08:00 AM - 10:00 AM")
    lunch_time = models.CharField(max_length=50, default="01:00 PM - 03:00 PM")
    dinner_time = models.CharField(max_length=50, default="08:00 PM - 10:00 PM")
    daily_price = models.IntegerField(default=150)
    monthly_price = models.IntegerField(default=4000)
    managed_by_caterer = models.BooleanField(default=False)
    caterer = models.ForeignKey('Caterer', on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_messes')
    caterer_name = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Mess for {self.hostel.name}"

class MessMenu(models.Model):
    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
        ('Sunday', 'Sunday'),
    ]
    MEAL_CHOICES = [
        ('Breakfast', 'Breakfast'),
        ('Lunch', 'Lunch'),
        ('Dinner', 'Dinner'),
    ]
    FOOD_TYPE_CHOICES = [
        ('Veg', 'Veg'),
        ('Non-Veg', 'Non-Veg'),
    ]

    mess = models.ForeignKey(Mess, on_delete=models.CASCADE, related_name='menus')
    day_of_week = models.CharField(max_length=15, choices=DAY_CHOICES)
    meal_type = models.CharField(max_length=15, choices=MEAL_CHOICES)
    food_type = models.CharField(max_length=10, choices=FOOD_TYPE_CHOICES)
    items = models.TextField(help_text="Provide comma-separated items", default="Dal, Roti, Rice")
    price = models.IntegerField(default=50)

    class Meta:
        unique_together = ('mess', 'day_of_week', 'meal_type', 'food_type')

    def __str__(self):
        return f"{self.mess.hostel.name} - {self.day_of_week} ({self.meal_type}) [{self.food_type}]"

class MessSubscription(models.Model):
    PLAN_CHOICES = [
        ('Daily', 'Daily'),
        ('Monthly', 'Monthly'),
    ]
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Expired', 'Expired'),
        ('Pending Payment', 'Pending Payment'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mess_subscriptions')
    mess = models.ForeignKey(Mess, on_delete=models.CASCADE)
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES)
    food_preference = models.CharField(max_length=10, choices=MessMenu.FOOD_TYPE_CHOICES, default='Veg')
    start_date = models.DateField(default=datetime.date.today)
    end_date = models.DateField()
    total_amount = models.IntegerField(default=0)
    payment_status = models.CharField(max_length=20, default='Pending')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending Payment')

    def __str__(self):
        return f"{self.user.username} - {self.plan_type} Mess Subscription"

class MessTransaction(models.Model):
    subscription = models.ForeignKey(MessSubscription, on_delete=models.CASCADE, related_name='transactions')
    transaction_id = models.CharField(max_length=100)
    amount = models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Success')

    def __str__(self):
        return f"Mess Txn {self.transaction_id} - ₹{self.amount}"

class CatererProposal(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='caterer_proposals')
    caterer = models.ForeignKey('Caterer', on_delete=models.CASCADE, related_name='proposals', null=True, blank=True)
    caterer_name = models.CharField(max_length=100)
    caterer_contact = models.CharField(max_length=50)
    proposal_text = models.TextField()
    food_license = models.FileField(upload_to='licenses/', null=True, blank=True)
    cleanliness_certificate = models.FileField(upload_to='licenses/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Proposal by {self.caterer_name} to {self.hostel.name}"
