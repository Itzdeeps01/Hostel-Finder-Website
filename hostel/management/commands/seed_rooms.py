import random
from django.core.management.base import BaseCommand
from hostel.models import Hostel, Room, User, Booking
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Seed rooms and mock bookings for testing the advanced booking selection'

    def handle(self, *args, **kwargs):
        hostels = Hostel.objects.all()
        if not hostels.exists():
            self.stdout.write(self.style.ERROR('No hostels found. Please add a hostel first.'))
            return

        room_types = ['1RK', '1BHK', '2BHK', '3BHK', 'Shared']
        floors = ['Ground Floor', '1st Floor', '2nd Floor', '3rd Floor']
        
        users = list(User.objects.all())
        if not users:
            self.stdout.write(self.style.WARNING('No users found to create mock bookings.'))

        self.stdout.write('Starting room seeding...')

        for hostel in hostels:
            # Create 3-5 rooms per hostel across different floors
            num_rooms = random.randint(3, 5)
            for i in range(num_rooms):
                room_type = random.choice(room_types)
                floor = random.choice(floors)
                
                # Assign capacity and price based on type roughly
                if room_type == '1RK':
                    capacity, price = 1, 8000
                elif room_type == '1BHK':
                    capacity, price = random.randint(1, 2), 10000
                elif room_type == '2BHK':
                    capacity, price = random.randint(2, 4), 7000 
                elif room_type == '3BHK':
                    capacity, price = random.randint(3, 6), 6500
                else:
                    capacity, price = random.randint(2, 4), 5000

                room, created = Room.objects.get_or_create(
                    hostel=hostel,
                    room_number=f"{floor[0]}{random.randint(10, 99)}",
                    defaults={
                        'room_type': room_type,
                        'floor': floor,
                        'capacity': capacity,
                        'price': price
                    }
                )
                
                if created:
                    self.stdout.write(f'Created Room {room.room_number} ({room.room_type}) at {hostel.name}')
                    
                    # If we have users, randomly book some beds to show availability
                    if users and random.choice([True, False]):
                        num_bookings = random.randint(1, capacity) # Can completely fill the room
                        for _ in range(num_bookings):
                            user = random.choice(users)
                            Booking.objects.create(
                                user=user,
                                hostel=hostel,
                                room=room,
                                check_in_date=date.today(),
                                check_out_date=date.today() + timedelta(days=30),
                                total_price=price,
                                status='Confirmed',
                                payment_status='Paid'
                            )
                            self.stdout.write(f'  - Added mock booking for {user.username} in Room {room.room_number}')

        self.stdout.write(self.style.SUCCESS('Successfully seeded rooms and mock bookings!'))
