import os
import django
from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'HostelFinder.settings')
django.setup()

from hostel.models import User, Hostel, Room, Booking, Owner

def run_test():
    client = Client(HTTP_HOST='localhost')
    
    # 1. Login as user
    user = User.objects.first()
    print(f"Logging in as {user.email}...")
    session = client.session
    session['user_id'] = user.id
    session['email'] = user.email
    session.save()
    
    # 2. Find a hostel and room
    room = Room.objects.first()
    hostel = room.hostel
    print(f"Testing Booking for: {hostel.name} - Room {room.room_number}")
    
    # 3. Submit Booking Form
    dummy_image = SimpleUploadedFile("test_image.jpg", b"file_content", content_type="image/jpeg")
    
    post_data = {
        'check_in': '2026-04-01',
        'check_out': '2026-05-01',
        'selected_room': room.id,
        'pg_name': hostel.name,
        'passport_image': dummy_image,
        'name': 'Test User',
        'dob': '2000-01-01',
        'mobile_no': '1234567890',
        'email_id': 'test@test.com',
        'aadhar_no': '123412341234',
        'college_company': 'Test Corp',
        'parent_name': 'Test Parent',
        'parent_mobile': '0987654321',
        'permanent_address': '123 Test St',
        'id_proof': dummy_image,
        'work_id': dummy_image,
    }
    
    print("\nSubmitting Booking POST request...")
    response = client.post(f'/book-hostel/{hostel.id}/', data=post_data)
    print(f"Response Status: {response.status_code}")
    
    if response.status_code == 302:
        print("Redirected successfully (likely to my_bookings)")
    else:
        print("Did not redirect as expected. Check form errors.")
        with open("test_out.html", "wb") as f:
            f.write(response.content)
        print("Error written to test_out.html")
        return
        
    booking = Booking.objects.filter(user=user).last()
    print(f"\nCreated Booking ID: {booking.id}")
    print(f"Status: {booking.status}")
    print(f"Total Price: {booking.total_price} (Expected around {room.price * 1})")
    
    # 4. Login as Owner
    print("\n--- Testing Owner Flow ---")
    owner = hostel.owner
    session = client.session
    session.clear()
    session['owner_id'] = owner.id
    session.save()
    
    # 5. Access Dashboards
    print("Fetching Owner Rooms...")
    r = client.get('/owner/rooms/')
    print(f"Rooms Dashboard Status: {r.status_code}")
    
    print("Fetching Tenant Records...")
    r = client.get('/owner/tenants/')
    print(f"Tenants Dashboard Status: {r.status_code}")
    
    # 6. Approve Booking
    print("\nApproving Booking...")
    # The room assignment form is gone, we just POST to update status
    r = client.post(f'/booking/status/{booking.id}/Approved/')
    print(f"Approval Redirect Status: {r.status_code}")
    
    booking.refresh_from_db()
    print(f"New Booking Status: {booking.status}")
    if booking.status == 'Approved' and booking.room == room:
         print("Booking successfully approved and room kept.")
    

if __name__ == '__main__':
    run_test()
