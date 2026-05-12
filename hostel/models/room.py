from django.db import models
from .hostel import Hostel

class Room(models.Model):
    ROOM_TYPES = (
        ('1RK', '1 RK'),
        ('1BHK', '1 BHK'),
        ('2BHK', '2 BHK'),
        ('3BHK', '3 BHK'),
        ('Shared', 'Shared Room'),
    )

    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='rooms')
    room_number = models.CharField(max_length=50)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, default='Shared')
    floor = models.CharField(max_length=50, default='Ground Floor')
    capacity = models.IntegerField(help_text="Total number of beds in this room/flat")
    price = models.IntegerField(default=0, help_text="Price per bed for this room type")

    def __str__(self):
        return f"{self.hostel.name} - Room {self.room_number} ({self.room_type})"
