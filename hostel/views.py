from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password
from django.views import View
from django.http import HttpResponse, JsonResponse
from datetime import datetime
import random
import json
from django.db.models import Sum, Q

from .models import (
    Hostel, Category, User, Owner, Amenity, Booking, Payment,
    TeamMember, Room, AdmissionForm, Meeting, IssueTicket, Notification, Caterer, LoginDetail,
    Mess, MessMenu, MessSubscription, MessTransaction, CatererProposal
)

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


# ---------------- USER SIDE ----------------

def index(request):
    hostels = Hostel.get_all_hostels()
    
    # Logic for recommended hostels
    recommended = hostels.filter(is_recommended=True)
    if not recommended.exists():
        # Fallback: Pick random 3 if available, else all
        items = list(hostels)
        if len(items) >= 3:
            recommended = random.sample(items, 3)
        else:
            recommended = items
            
    return render(request, 'index.html', {'hostels': hostels, 'recommended_hostels': recommended})


def hostels(request):
    hostels = Hostel.get_all_hostels()
    return render(request, 'hostels.html', {'hostels': hostels})


def hostel_detail(request, id):
    hostel = Hostel.objects.get(id=id)
    recommended_hostels = Hostel.objects.exclude(id=id)[:6]
    
    # Calculate available beds
    available_beds = 0
    for r in hostel.rooms.all():
        active_bookings_count = Booking.objects.filter(room=r, status='Confirmed').count()
        availability = r.capacity - active_bookings_count
        if availability > 0:
            available_beds += availability

    return render(request, 'hostel_detail.html', {
        'hostel': hostel,
        'recommended_hostels': recommended_hostels,
        'available_beds': available_beds
    })


class Signup(View):
    def get(self, request):
        return render(request, 'signup.html')

    def post(self, request):
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('conpassword')

        if password != confirm:
            return render(request, 'signup.html', {'error': 'Passwords do not match'})

        if User.get_userby_email(email):
            return render(request, 'signup.html', {'error': 'Email already exists'})

        user = User(username=username, email=email, password=make_password(password))
        user.register()
        return redirect('login')


class Login(View):
    def get(self, request):
        return render(request, 'login.html')

    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = User.get_userby_email(email)
        ip = get_client_ip(request)
        if user and check_password(password, user.password):
            request.session['user_id'] = user.id
            LoginDetail.objects.create(email_or_username=email, role='User', ip_address=ip, status='Success')
            return redirect('homepage')

        LoginDetail.objects.create(email_or_username=email, role='User', ip_address=ip, status='Failed')
        return render(request, 'login.html', {'error': 'Invalid email or password'})
    


# ---------------- OWNER AUTH ----------------

class OwnerSignup(View):

    def get(self, request):
        return render(request, 'ownersignup.html')

    def post(self, request):
        postData = request.POST
        username = postData.get('username')
        email = postData.get('email')
        phone = postData.get('phone')
        password = postData.get('password')
        confirm_password = postData.get('conpassword')

        if password != confirm_password:
            return render(request, 'ownersignup.html', {
                'error': "Passwords do not match"
            })

        if Owner.objects.filter(email=email).exists():
            return render(request, 'ownersignup.html', {
                'error': "Email already registered"
            })

        owner = Owner(
            name=username,
            email=email,
            phone=phone,
            password=make_password(password)
        )
        owner.save()

        return redirect('ownerlogin')


class OwnerLogin(View):

    def get(self, request):
        return render(request, 'ownerlogin.html')

    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')

        owner = Owner.objects.filter(email=email).first()
        ip = get_client_ip(request)

        if owner and owner.password and check_password(password, owner.password):
            request.session['owner_id'] = owner.id
            request.session['email'] = owner.email
            LoginDetail.objects.create(email_or_username=email, role='Owner', ip_address=ip, status='Success')
            return redirect('owner_dashboard')

        LoginDetail.objects.create(email_or_username=email, role='Owner', ip_address=ip, status='Failed')
        return render(request, 'ownerlogin.html', {
            'error': 'Invalid email or password'
        })

class CatererSignup(View):
    def get(self, request):
        return render(request, 'caterersignup.html')

    def post(self, request):
        postData = request.POST
        name = postData.get('name')
        phone = postData.get('phone')
        email = postData.get('email')
        password = postData.get('password')
        cpassword = postData.get('cpassword')

        if password != cpassword:
            return render(request, 'caterersignup.html', {'error': 'Passwords do not match'})
        if Caterer.objects.filter(email=email).exists():
            return render(request, 'caterersignup.html', {'error': 'Email Address Already Registered'})
            
        caterer = Caterer(name=name, phone=phone, email=email, password=password)
        caterer.password = make_password(caterer.password)
        caterer.register()
        return redirect('homepage')

class CatererLogin(View):
    def get(self, request):
        return render(request, 'catererlogin.html')

    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')

        caterer = Caterer.objects.filter(email=email).first()
        if caterer and check_password(password, caterer.password):
            request.session['caterer_id'] = caterer.id
            request.session['email'] = caterer.email
            return redirect('caterer_dashboard')
        else:
            return render(request, 'catererlogin.html', {'error': 'Invalid email or password'})

def ownerindex(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')
    return redirect('owner_dashboard')


# ---------------- OWNER DASHBOARD ----------------

def owner_dashboard(request):
    owner_id = request.session.get('owner_id')
    if not owner_id:
        return redirect('ownerlogin')

    # Get hostels owned by this owner
    hostels = Hostel.objects.filter(owner_id=owner_id)
    
    # Get all bookings for these hostels
    bookings = Booking.objects.filter(hostel__in=hostels).order_by('-created_at')

    # Calculate Stats
    total_hostels = hostels.count()
    total_bookings = bookings.count()
    pending_bookings = bookings.filter(status='Pending').count()
    
    # Calculate Revenue Separation
    confirmed_bookings = bookings.filter(status='Confirmed')
    agg_data = confirmed_bookings.aggregate(Sum('total_price'), Sum('mess_fee_total'))
    
    total_price_sum = agg_data['total_price__sum'] or 0
    total_mess_fee = agg_data['mess_fee_total__sum'] or 0
    
    # Hostel core rent
    hostel_rent_revenue = total_price_sum - total_mess_fee
    
    # Mess Revenue Sharing (20% to Owner)
    owner_mess_share = int(total_mess_fee * 0.20)
    
    # Net Revenue for Owner
    total_revenue = hostel_rent_revenue + owner_mess_share

    return render(request, 'dashboard.html', {
        'total_hostels': total_hostels,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'total_revenue': total_revenue,
        'hostel_rent_revenue': hostel_rent_revenue,
        'total_mess_fee': total_mess_fee,
        'owner_mess_share': owner_mess_share,
        'recent_bookings': bookings[:5]
    })


def add_hostel(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')

    categories = Category.objects.all()

    if request.method == 'POST':
        owner_id = request.session.get('owner_id')
        category_id = request.POST.get('category_id')

        if not Owner.objects.filter(id=owner_id).exists():
            return redirect('ownerlogin')

        if not Category.objects.filter(id=category_id).exists():
            return render(request, 'addhostel.html', {
                'categories': categories,
                'error': 'Invalid category selected'
            })

        Hostel.objects.create(
            name=request.POST.get('name'),
            rent=request.POST.get('rent'),
            address=request.POST.get('address'),
            description=request.POST.get('description'),
            image=request.FILES.get('image'),
            owner_id=owner_id,
            category_id=category_id
        )

        return redirect('owner_hostels')

    return render(request, 'addhostel.html', {
        'categories': categories
    })


def owner_hostels(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')

    owner_id = request.session.get('owner_id')
    hostels = Hostel.objects.filter(owner_id=owner_id)

    return render(request, 'hostels.html', {'hostels': hostels})


def owner_bookings(request):
    owner_id = request.session.get('owner_id')

    if not owner_id:
        return redirect('ownerlogin')

    bookings = (
        Booking.objects
        .filter(hostel__owner_id=owner_id)
        .select_related('user', 'hostel')
        .order_by('-created_at')
    )

    return render(request, 'bookings.html', {
        'bookings': bookings
    })


def owner_users(request):
    users = User.objects.filter(
        booking__hostel__owner_id=request.session.get('owner_id')
    ).distinct()
    return render(request, 'users.html', {'users': users})


def add_category(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')

    if request.method == 'POST':
        name = request.POST.get('name')

        if Category.objects.filter(name=name).exists():
            return render(request, 'add_category.html', {
                'error': 'Category already exists'
            })

        Category.objects.create(name=name)
        return redirect('add_category')

    return render(request, 'add_category.html')

# ---------------- BOOKING & PAYMENT ----------------

def owner_rooms(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')
    
    owner = Owner.objects.get(id=request.session.get('owner_id'))
    hostels = Hostel.objects.filter(owner=owner)
    rooms_qs = Room.objects.filter(hostel__owner=owner).order_by('hostel', 'floor', 'room_number')
    
    rooms = list(rooms_qs)
    for r in rooms:
        active_bookings = Booking.objects.filter(room=r, status='Confirmed').count()
        r.available_beds = r.capacity - active_bookings
        r.is_fully_booked = r.available_beds <= 0
        r.active_bookings = active_bookings
    
    if request.method == 'POST':
        hostel_id = request.POST.get('hostel_id')
        room_number = request.POST.get('room_number')
        room_type = request.POST.get('room_type')
        floor = request.POST.get('floor')
        capacity = request.POST.get('capacity')
        price = request.POST.get('price')
        
        hostel = Hostel.objects.get(id=hostel_id, owner=owner)
        Room.objects.create(
            hostel=hostel,
            room_number=room_number,
            room_type=room_type,
            floor=floor,
            capacity=capacity,
            price=price
        )
        return redirect('owner_rooms')
        
    return render(request, 'owner_rooms.html', {
        'rooms': rooms,
        'hostels': hostels,
        'room_types': Room.ROOM_TYPES
    })

def tenant_records(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')
        
    owner = Owner.objects.get(id=request.session.get('owner_id'))
    
    # Get all confirmed bookings for this owner's hostels
    confirmed_bookings = Booking.objects.filter(
        hostel__owner=owner, 
        status='Confirmed'
    ).select_related('user', 'room', 'hostel')
    
    # Organize by hostel -> room -> tenants
    records = {}
    hostels = Hostel.objects.filter(owner=owner)
    for h in hostels:
        records[h] = {}
        for r in h.rooms.all():
            records[h][r] = {
                'capacity': r.capacity,
                'tenants': [],
                'available': r.capacity
            }
            
    for b in confirmed_bookings:
        if b.room:
            h = b.hostel
            r = b.room
            if h in records and r in records[h]:
                records[h][r]['tenants'].append(b.user)
                records[h][r]['available'] = r.capacity - len(records[h][r]['tenants'])
                
    return render(request, 'tenant_records.html', {'records': records})

def book_hostel(request, hostel_id):
    if not request.session.get('user_id'):
        return redirect('login')
        
    user = User.objects.get(id=request.session.get('user_id'))
    hostel = get_object_or_404(Hostel, id=hostel_id)
    
    # Calculate available rooms for display
    rooms = hostel.rooms.all().order_by('floor', 'room_type')
    available_rooms = []
    
    for r in rooms:
        active_bookings_count = Booking.objects.filter(
            room=r,
            status='Confirmed'
        ).count()
        
        availability = r.capacity - active_bookings_count
        if availability > 0:
            available_rooms.append({
                'room': r,
                'available': availability
            })
    
    if request.method == 'POST':
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        room_id = request.POST.get('selected_room')
        
        # We need check_in and check_out to calculate price. In JS we do it dynamically, here we'll re-calculate or accept a hidden field. Let's strictly calculate server-side.
        if not check_in or not check_out or not room_id:
            return render(request, 'book_hostel.html', {
                'hostel': hostel, 
                'available_rooms': available_rooms,
                'error': 'Please select dates and a room.'
            })
            
        selected_room = get_object_or_404(Room, id=room_id, hostel=hostel)
            
        from datetime import datetime
        d1 = datetime.strptime(check_in, '%Y-%m-%d')
        d2 = datetime.strptime(check_out, '%Y-%m-%d')
        days = (d2 - d1).days
        
        if days <= 0:
            return render(request, 'book_hostel.html', {
                'hostel': hostel, 
                'available_rooms': available_rooms,
                'error': 'Check-out date must be after check-in date.'
            })
            
        # Base price per day
        base_price = int(round((selected_room.price / 30) * days))
        total_price = base_price
        
        # Long Stay Discount
        if days >= 180:
            total_price -= int(round(base_price * 0.20))
            
        # Referral Discount (mock check)
        ref_code = request.POST.get('referral_code', '').strip().upper()
        if ref_code == 'WELCOME500':
            total_price -= 500
        elif ref_code == 'INVITE10':
            total_price -= 200
            
        if total_price < 0:
            total_price = 0

        # Handle Mess Plan Integration
        mess_plan = request.POST.get('mess_plan', 'None')
        includes_mess = False
        mess_fee_total = 0
        if mess_plan == 'Monthly' and hasattr(hostel, 'mess') and hostel.mess.is_active:
            includes_mess = True
            months = max(1, int(round(days / 30)))
            mess_fee_total = hostel.mess.monthly_price * months
            total_price += mess_fee_total

        payment_plan = request.POST.get('payment_plan', 'Full')
        premium = 0
        installment_count = 1
        
        if payment_plan == '6-Months':
            premium = int(round(total_price * 0.05))
            installment_count = 2 # e.g. twice a year
        elif payment_plan == '3-Months':
            premium = int(round(total_price * 0.10))
            installment_count = 4 # e.g. 4 times a year
        elif payment_plan == 'Monthly':
            premium = int(round(total_price * 0.12))
            installment_count = max(1, int(round(days / 30))) # installments according to months staying

        total_price += premium
        installment_amount = int(round(total_price / installment_count))

        try:
            booking = Booking.objects.create(
                user=user,
                hostel=hostel,
                room=selected_room,
                check_in_date=check_in,
                check_out_date=check_out,
                total_price=total_price,
                includes_monthly_mess=includes_mess,
                mess_fee_total=mess_fee_total,
                payment_plan=payment_plan,
                installment_amount=installment_amount,
                status='Pending Approval',
                payment_status='Pending'
            )
            
            # 2. Create Admission Form
            AdmissionForm.objects.create(
                booking=booking,
                pg_name=request.POST.get('pg_name', hostel.name),
                joining_date=check_in,
                passport_image=request.FILES.get('passport_image'),
                name=user.username,
                email_id=user.email,
                dob=request.POST.get('dob', '2000-01-01'), # Provide default if empty
                mobile_no=request.POST.get('mobile_no', ''),
                aadhar_no=request.POST.get('aadhar_no', ''),
                college_company=request.POST.get('college_company', ''),
                parent_name=request.POST.get('parent_name', ''),
                parent_mobile=request.POST.get('parent_mobile', ''),
                permanent_address=request.POST.get('permanent_address', ''),
                id_proof=request.FILES.get('id_proof'),
                work_id=request.FILES.get('work_id')
            )
            
            return redirect('my_bookings')
            
        except Exception as e:
            # Add simple error message handling, ideally redirect back with msg
            return render(request, 'book_hostel.html', {
                'hostel': hostel, 
                'available_rooms': available_rooms,
                'error': f'An error occurred: {str(e)}'
            })
        
    return render(request, 'book_hostel.html', {
        'hostel': hostel,
        'available_rooms': available_rooms
    })


def my_bookings(request):
    if not request.session.get('user_id'):
        return redirect('login')
        
    user_id = request.session.get('user_id')
    bookings = Booking.objects.filter(user_id=user_id).order_by('-created_at')
    
    for booking in bookings:
        booking.is_paid = booking.payments.filter(status='Success').exists()
            
    return render(request, 'my_bookings.html', {'bookings': bookings})

def room_details(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
        
    booking = Booking.objects.get(id=booking_id)
    if booking.user.id != request.session.get('user_id') or booking.status != 'Confirmed':
        return redirect('my_bookings')
        
    room = booking.room
    flatmates = []
    available_beds = 0
    
    if room:
        active_bookings = Booking.objects.filter(room=room, status='Confirmed')
        flatmates = [b.user for b in active_bookings if b.user.id != booking.user.id]
        available_beds = room.capacity - active_bookings.count()
        
    return render(request, 'room_details.html', {
        'booking': booking,
        'room': room,
        'flatmates': flatmates,
        'available_beds': available_beds
    })

def schedule_meeting(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
        
    booking = Booking.objects.get(id=booking_id)
    if booking.user.id != request.session.get('user_id') or booking.status != 'Confirmed':
        return redirect('my_bookings')
        
    if request.method == 'POST':
        date_time_str = request.POST.get('date_time')
        purpose = request.POST.get('purpose', 'Visit')
        date_time = datetime.strptime(date_time_str, '%Y-%m-%dT%H:%M')
        
        Meeting.objects.create(
            user=booking.user,
            hostel=booking.hostel,
            date_time=date_time,
            purpose=purpose
        )
        return redirect('my_bookings') # or a meetings list page
        
    return render(request, 'schedule_meeting.html', {'booking': booking})

def raise_issue(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
        
    booking = Booking.objects.get(id=booking_id)
    if booking.user.id != request.session.get('user_id') or booking.status != 'Confirmed':
        return redirect('my_bookings')
        
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        
        IssueTicket.objects.create(
            user=booking.user,
            hostel=booking.hostel,
            room=booking.room,
            title=title,
            description=description
        )
        return redirect('my_bookings') # or an issues list page
        
    return render(request, 'raise_issue.html', {'booking': booking})


def update_booking_status(request, booking_id, status):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')

    booking = get_object_or_404(Booking, id=booking_id)
    
    # Optional security check to ensure this owner owns the hostel
    # owner = Owner.objects.get(id=request.session.get('owner_id'))
    # if booking.hostel.owner != owner:
    #     return redirect('owner_bookings')
        
    valid_statuses = ['Pending Approval', 'Approved', 'Confirmed', 'Rejected', 'Cancelled']
    if status in valid_statuses:
        booking.status = status
        booking.save()
        
    return redirect('owner_bookings')


def view_admission_form(request, booking_id):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')
        
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.hostel.owner.id != request.session.get('owner_id'):
        return redirect('owner_bookings')
        
    admission_form = AdmissionForm.objects.filter(booking=booking).first()
    
    if not admission_form:
        # Fallback for bookings created before the required fields were patched
        admission_form = AdmissionForm.objects.create(
            booking=booking,
            pg_name=booking.hostel.name,
            joining_date=booking.check_in_date,
            name=booking.user.username,
            email_id=booking.user.email,
            dob='2000-01-01',
            mobile_no='N/A',
            aadhar_no='N/A',
            college_company='N/A',
            parent_name='N/A',
            parent_mobile='N/A',
            permanent_address='N/A'
        )
    
    return render(request, 'view_admission_form.html', {
        'booking': booking,
        'admission_form': admission_form,
    })


def make_payment(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
        
    booking = Booking.objects.get(id=booking_id)
    
    if booking.status not in ['Approved', 'Confirmed', 'Pending']:
        return HttpResponse("Booking not approved or confirmed yet.")
        
    total_paid = sum([p.amount for p in booking.payments.filter(status='Success')])
    amount_due = booking.total_price - total_paid

    if amount_due <= 0:
         return HttpResponse("Payment fully settled.")

    # How much to pay this time? The installment_amount, but capped at amount_due
    payment_amount = min(booking.installment_amount, amount_due)

    if request.method == 'POST':
        mode = request.POST.get('mode')
        transaction_id = request.POST.get('transaction_id')
        
        if not transaction_id:
            import random
            transaction_id = str(random.randint(100000000000, 999999999999))
        
        Payment.objects.create(
            booking=booking,
            transaction_id=transaction_id,
            amount=payment_amount,
            payment_mode=mode,
            status='Success'
        )
        
        new_total_paid = total_paid + payment_amount
        if booking.status == 'Approved':
            booking.status = 'Confirmed'
        
        if new_total_paid >= booking.total_price:
            booking.payment_status = 'Success'
            payment_type = 'Fees Paid'
        else:
            booking.payment_status = 'Partial'
            payment_type = 'Installment Paid'
            
        booking.save()
        
        # Calculate new amount due
        new_amount_due = booking.total_price - new_total_paid
        
        # Create User Notification
        user_msg = f"Payment of \u20b9{payment_amount} successful for {booking.hostel.name}. Remaining Balance: \u20b9{new_amount_due}."
        Notification.objects.create(
            user=booking.user,
            notification_type=payment_type,
            message=user_msg
        )
        
        # Create Owner Notification
        owner_msg = f"Received payment of \u20b9{payment_amount} from {booking.user.username} for {booking.hostel.name}. Remaining Balance for this booking: \u20b9{new_amount_due}."
        Notification.objects.create(
            owner=booking.hostel.owner,
            notification_type=payment_type,
            message=owner_msg
        )
            
        return redirect('payment_success')
        
    print(f"DEBUG: Booking ID: {booking.id}, Expected Installment: {payment_amount}")
    return render(request, 'make_payment.html', {
        'booking': booking, 
        'payment_amount': payment_amount,
        'total_paid': total_paid,
        'amount_due': amount_due
    })


def payment_success(request):
    return render(request, 'payment_success.html')

def contact_owner(request, hostel_id):
    hostel = Hostel.objects.get(id=hostel_id)
    owner = hostel.owner   

    return render(request, 'contact_owner.html', {
        'hostel': hostel,
        'owner': owner
    })

def hostel_search(request):
    hostels = Hostel.objects.all()

    location = request.GET.get('location')
    category = request.GET.get('category')
    max_budget = request.GET.get('max_budget')
    room_type = request.GET.get('room_type')

    # Filter by location / college
    if location:
        hostels = hostels.filter(
            address__icontains=location
        )

    # Filter by category (Girls / Boys)
    if category:
        hostels = hostels.filter(
            category__name__icontains=category
        )

    # Filter by max budget
    if max_budget:
        hostels = hostels.filter(
            rent__lte=max_budget
        )

    # Filter by room type (if exists in model)
    if room_type:
        hostels = hostels.filter(
            room_type__icontains=room_type
        )

    return render(request, 'index.html', {
        'hostels': hostels
    })

class SearchHostels(View):

    def get(self, request):
        location = request.GET.get("location")
        gender = request.GET.get("gender")
        budget = request.GET.get("budget")

        hostels = Hostel.objects.all()

        if location:
            hostels = hostels.filter(address__icontains=location)

        if gender and gender != "any":
            hostels = hostels.filter(category__name__icontains=gender)

        if budget:
            hostels = hostels.filter(rent__lte=budget)

        return render(request, "index.html", {"hostels": hostels})



def offers(request):
    return render(request, 'offers.html')


def contact_us(request):
    team_members = TeamMember.objects.all()
    return render(request, 'contact_us.html', {'team_members': team_members})


def about_us(request):
    return render(request, 'about_us.html')


def user_profile(request):
    if not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'user_profile.html')


def owner_profile(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')
    return render(request, 'owner_profile.html')


def logout_view(request):
    request.session.flush()
    return redirect('homepage')



# ---------------- CHATBOT API ----------------
import json
from django.http import JsonResponse
from django.db.models import Q

def chat_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '').lower()
            
            response_text = "I'm sorry, I didn't quite catch that. Can you ask about a specific hostel or booking?"

            # 1. Identify Intent: Booking Help
            if 'book' in message or 'booking' in message:
                response_text = "To book a hostel: 1. Go to the 'Hostels' page. 2. Click on a hostel. 3. Click 'Book Now'. We offer a 20% discount for stays of 6 months or more!"

            # 2. Identify Intent: Specific Hostel Info
            # Try to find a hostel name in the message
            # This is a simple heuristic: check if any existing hostel name is a substring of the message
            all_hostels = Hostel.objects.all()
            found_hostel = None
            for hostel in all_hostels:
                if hostel.name.lower() in message:
                    found_hostel = hostel
                    break
            
            if found_hostel:
                if 'address' in message or 'where' in message or 'location' in message:
                    response_text = f"📍 {found_hostel.name} is located at: {found_hostel.address}."
                elif 'owner' in message or 'contact' in message or 'phone' in message or 'call' in message:
                    response_text = f"👤 The owner of {found_hostel.name} is {found_hostel.owner.name}. You can contact them at {found_hostel.owner.phone}."
                elif 'price' in message or 'rent' in message or 'cost' in message:
                    response_text = f"💰 Generally, the rent for {found_hostel.name} is ₹{found_hostel.rent}/month."
                else:
                    response_text = f"I found {found_hostel.name}! You can ask me about its address, owner, or rent."
            
            elif 'hostel' in message and not found_hostel:
                 response_text = "I can tell you about specific hostels. Please mention the hostel name, for example: 'Where is Sunshine Hostel?'"

            # 3. General Greetings
            if 'hi' in message or 'hello' in message or 'hey' in message:
                response_text = "Hello! 👋 I'm your HostelFinder assistant. Ask me about bookings or specific hostel details!"

            return JsonResponse({'response': response_text})
        except Exception as e:
             return JsonResponse({'response': "Error processing your request."}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

# ---------------- DOWNLOADS ----------------

def download_receipt(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
    booking = get_object_or_404(Booking, id=booking_id, user_id=request.session.get('user_id'))
    payments = booking.payments.filter(status='Success').order_by('-date')
    return render(request, 'receipt_doc.html', {'booking': booking, 'payments': payments})

def download_admission_form(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
    booking = get_object_or_404(Booking, id=booking_id, user_id=request.session.get('user_id'))
    admission_form = AdmissionForm.objects.filter(booking=booking).first()
    
    if not admission_form:
        # Fallback
        admission_form = AdmissionForm.objects.create(
            booking=booking,
            pg_name=booking.hostel.name,
            joining_date=booking.check_in_date,
            name=booking.user.username,
            email_id=booking.user.email,
            dob='2000-01-01',
            mobile_no='N/A',
            aadhar_no='N/A',
            college_company='N/A',
            parent_name='N/A',
            parent_mobile='N/A',
            permanent_address='N/A'
        )
        
    return render(request, 'admission_doc.html', {'booking': booking, 'admission_form': admission_form})

def download_consent_form(request, booking_id):
    if not request.session.get('user_id'):
        return redirect('login')
    booking = get_object_or_404(Booking, id=booking_id, user_id=request.session.get('user_id'))
    return render(request, 'consent_doc.html', {'booking': booking})


# ---------------- OWNER ACTIONS ----------------

def owner_transactions(request):
    owner_id = request.session.get('owner_id')
    if not owner_id:
        return redirect('ownerlogin')
        
    payments = Payment.objects.filter(booking__hostel__owner_id=owner_id).order_by('-date')
    
    # Simple filtering
    status_filter = request.GET.get('status')
    if status_filter:
        payments = payments.filter(status=status_filter)
        
    date_filter = request.GET.get('date')
    if date_filter:
        payments = payments.filter(date__date=date_filter)

    return render(request, 'owner_transactions.html', {'payments': payments})

def evict_tenant(request, booking_id):
    owner_id = request.session.get('owner_id')
    if not owner_id:
        return redirect('ownerlogin')
        
    booking = get_object_or_404(Booking, id=booking_id, hostel__owner_id=owner_id)
    
    if request.method == 'POST':
        reason = request.POST.get('eviction_reason')
        if reason:
            booking.status = 'Evicted'
            booking.eviction_reason = reason
            booking.save()
            
            # Make sure we free up the room capacity by making booking.room = None or treating 'Evicted' as not occupied.
            # In our room capacity logic we only count 'Confirmed' status, so 'Evicted' will automatically free up the bed.
        return redirect('owner_bookings')
        
    return render(request, 'evict_tenant.html', {'booking': booking})

# ---------------- NOTIFICATIONS ----------------
from django.utils import timezone

def check_overdue_notifications(user=None, owner=None):
    bookings = Booking.objects.filter(status='Confirmed').exclude(payment_status='Success')
    if user:
        bookings = bookings.filter(user=user)
    if owner:
        bookings = bookings.filter(hostel__owner=owner)
        
    for b in bookings:
        total_paid = sum([p.amount for p in b.payments.filter(status='Success')])
        amount_due = b.total_price - total_paid
        
        if amount_due > 0:
            msg = f"Fees not paid for Booking of {b.hostel.name}. Amount Due: \u20b9{amount_due}."
            
            today = timezone.now().date()
            if user:
                already_notified = Notification.objects.filter(
                    user=user,
                    notification_type='Fees Not Paid', 
                    message=msg
                ).exists()
                if not already_notified:
                    Notification.objects.create(user=user, notification_type='Fees Not Paid', message=msg)
                    
            if owner:
                owner_msg = f"Fees not paid by {b.user.username} for {b.hostel.name}. Amount Due: \u20b9{amount_due}."
                already_notified_owner = Notification.objects.filter(
                    owner=owner,
                    notification_type='Fees Not Paid', 
                    message=owner_msg
                ).exists()
                if not already_notified_owner:
                    Notification.objects.create(owner=owner, notification_type='Fees Not Paid', message=owner_msg)

def user_notifications(request):
    if not request.session.get('user_id'):
        return redirect('login')
    
    user = User.objects.get(id=request.session.get('user_id'))
    check_overdue_notifications(user=user)
    
    filter_type = request.GET.get('type')
    filter_read = request.GET.get('status')
    
    notifications = Notification.objects.filter(user=user).order_by('-created_at')
    
    if filter_type and filter_type != 'All':
        notifications = notifications.filter(notification_type=filter_type)
    if filter_read == 'Unread':
        notifications = notifications.filter(is_read=False)
    elif filter_read == 'Read':
        notifications = notifications.filter(is_read=True)
        
    return render(request, 'user_notifications.html', {'notifications': notifications})

def owner_notifications(request):
    if not request.session.get('owner_id'):
        return redirect('ownerlogin')
        
    owner = Owner.objects.get(id=request.session.get('owner_id'))
    check_overdue_notifications(owner=owner)
    
    filter_type = request.GET.get('type')
    filter_read = request.GET.get('status')
    
    notifications = Notification.objects.filter(owner=owner).order_by('-created_at')
    
    if filter_type and filter_type != 'All':
        notifications = notifications.filter(notification_type=filter_type)
    if filter_read == 'Unread':
        notifications = notifications.filter(is_read=False)
    elif filter_read == 'Read':
        notifications = notifications.filter(is_read=True)
        
    return render(request, 'owner_notifications.html', {'notifications': notifications})

def mark_notification_read(request, notification_id):
    notif = get_object_or_404(Notification, id=notification_id)
    notif.is_read = True
    notif.save()
    
    # Redirect back to referring page or sensible default
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('homepage')

# ---------------- MESS SYSTEM ----------------

def caterer_pitch(request):
    hostels = Hostel.objects.all()
    if request.method == 'POST':
        hostel_id = request.POST.get('hostel_id')
        caterer_name = request.POST.get('caterer_name')
        caterer_contact = request.POST.get('caterer_contact')
        proposal_text = request.POST.get('proposal_text')
        
        hostel = get_object_or_404(Hostel, id=hostel_id)
        CatererProposal.objects.create(
            hostel=hostel,
            caterer_name=caterer_name,
            caterer_contact=caterer_contact,
            proposal_text=proposal_text
        )
        return render(request, 'caterer_pitch.html', {'success': True, 'hostels': hostels})
    
    return render(request, 'caterer_pitch.html', {'hostels': hostels})

def owner_mess_management(request):
    owner_id = request.session.get('owner_id')
    if not owner_id:
        return redirect('ownerlogin')
    
    owner = Owner.objects.get(id=owner_id)
    hostels = Hostel.objects.filter(owner=owner)
    
    if not hostels.exists():
        return render(request, 'owner_mess.html', {'error': 'You lack registered hostels.'})
        
    # By default manage the first hostel's mess, or get from GET
    selected_hostel_id = request.GET.get('hostel_id', hostels.first().id)
    selected_hostel = get_object_or_404(Hostel, id=selected_hostel_id, owner=owner)
    
    mess, created = Mess.objects.get_or_create(hostel=selected_hostel)
    
    if request.method == 'POST':
        # Update Mess Settings
        if 'update_settings' in request.POST:
            mess.is_active = request.POST.get('is_active') == 'on'
            mess.breakfast_time = request.POST.get('breakfast_time', mess.breakfast_time)
            mess.lunch_time = request.POST.get('lunch_time', mess.lunch_time)
            mess.dinner_time = request.POST.get('dinner_time', mess.dinner_time)
            mess.daily_price = request.POST.get('daily_price', mess.daily_price)
            mess.monthly_price = request.POST.get('monthly_price', mess.monthly_price)
            mess.managed_by_caterer = request.POST.get('managed_by_caterer') == 'on'
            mess.caterer_name = request.POST.get('caterer_name', mess.caterer_name)
            mess.save()
            
        # Update Menu
        elif 'update_menu' in request.POST:
            day = request.POST.get('day_of_week')
            meal = request.POST.get('meal_type')
            food = request.POST.get('food_type')
            items = request.POST.get('items')
            
            menu_obj, m_created = MessMenu.objects.get_or_create(
                mess=mess, day_of_week=day, meal_type=meal, food_type=food
            )
            price = request.POST.get('price')
            if price:
                menu_obj.price = int(price)
            menu_obj.items = items
            menu_obj.save()
            
        # Manage Proposal
        elif 'update_proposal' in request.POST:
            proposal_id = request.POST.get('proposal_id')
            action = request.POST.get('action')
            prop = get_object_or_404(CatererProposal, id=proposal_id, hostel=selected_hostel)
            if action == 'Accept':
                prop.status = 'Accepted'
                prop.save()
                mess.managed_by_caterer = True
                mess.caterer_name = prop.caterer_name
                mess.caterer = prop.caterer
                mess.is_active = True
                mess.save()
                
                # Seed automatic indian menu if it's empty
                days = dict(MessMenu.DAY_CHOICES).keys()
                for day in days:
                    MessMenu.objects.get_or_create(mess=mess, day_of_week=day, meal_type='Breakfast', food_type='Veg', defaults={'items': 'Poha, Jalebi, Chai', 'price': 40})
                    MessMenu.objects.get_or_create(mess=mess, day_of_week=day, meal_type='Breakfast', food_type='Non-Veg', defaults={'items': 'Bread Omelette, Tea', 'price': 50})
                    MessMenu.objects.get_or_create(mess=mess, day_of_week=day, meal_type='Lunch', food_type='Veg', defaults={'items': 'Roti, Dal Tadka, Jeera Rice, Paneer Masala', 'price': 80})
                    MessMenu.objects.get_or_create(mess=mess, day_of_week=day, meal_type='Lunch', food_type='Non-Veg', defaults={'items': 'Roti, Dal, Rice, Chicken Curry', 'price': 120})
                    MessMenu.objects.get_or_create(mess=mess, day_of_week=day, meal_type='Dinner', food_type='Veg', defaults={'items': 'Chapati, Rajma, Rice, Salad', 'price': 80})
                    MessMenu.objects.get_or_create(mess=mess, day_of_week=day, meal_type='Dinner', food_type='Non-Veg', defaults={'items': 'Chapati, Egg Curry, Rice, Salad', 'price': 100})
            elif action == 'Reject':
                prop.status = 'Rejected'
                prop.save()
                
        return redirect(f'/owner/mess/?hostel_id={selected_hostel_id}')

    menus = MessMenu.objects.filter(mess=mess)
    proposals = CatererProposal.objects.filter(hostel=selected_hostel).order_by('-submitted_at')
    subscriptions = MessSubscription.objects.filter(mess=mess).order_by('-start_date')
    active_subs = subscriptions.filter(status='Active')
    revenue = MessTransaction.objects.filter(subscription__mess=mess, status='Success').aggregate(Sum('amount'))['amount__sum'] or 0

    return render(request, 'owner_mess.html', {
        'hostels': hostels,
        'selected_hostel': selected_hostel,
        'mess': mess,
        'menus': menus,
        'proposals': proposals,
        'subscriptions': subscriptions,
        'active_subs': active_subs,
        'revenue': revenue
    })

def user_mess_dashboard(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
        
    user = User.objects.get(id=user_id)
    subscriptions = MessSubscription.objects.filter(user=user).order_by('-start_date')
    
    return render(request, 'user_mess.html', {
        'subscriptions': subscriptions
    })

def subscribe_mess(request, hostel_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
        
    hostel = get_object_or_404(Hostel, id=hostel_id)
    mess = getattr(hostel, 'mess', None)
    if not mess or not mess.is_active:
        return redirect('hostel_detail', id=hostel_id)
        
    if request.method == 'POST':
        plan = request.POST.get('plan_type')
        food_pref = request.POST.get('food_preference', 'Veg')
        
        from datetime import date, timedelta
        start = date.today()
        if plan == 'Daily':
            end = start + timedelta(days=1)
            amt = mess.daily_price
        else: # Monthly
            end = start + timedelta(days=30)
            amt = mess.monthly_price
            
        sub = MessSubscription.objects.create(
            user_id=user_id, mess=mess, plan_type=plan, food_preference=food_pref,
            start_date=start, end_date=end, total_amount=amt, payment_status='Pending'
        )
        return redirect('user_mess_dashboard')
        
    return redirect('hostel_detail', id=hostel_id)

def make_mess_payment(request, sub_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
        
    sub = get_object_or_404(MessSubscription, id=sub_id, user_id=user_id)
    
    if sub.payment_status == 'Success':
        return HttpResponse("Already paid.")
        
    if request.method == 'POST':
        mode = request.POST.get('mode', 'UPI')
        txid = request.POST.get('transaction_id')
        
        if not txid:
            import random
            txid = str(random.randint(100000000000, 999999999999))
        
        MessTransaction.objects.create(
            subscription=sub, transaction_id=txid, amount=sub.total_amount, status='Success'
        )
        sub.payment_status = 'Success'
        sub.status = 'Active'
        sub.save()
        return redirect('user_mess_dashboard')
        
    return render(request, 'make_mess_payment.html', {'subscription': sub})

# ---------------- ISSUE MANAGEMENT ----------------

def my_issues(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
        
    issues = IssueTicket.objects.filter(user_id=user_id).order_by('-created_at')
    return render(request, 'my_issues.html', {'issues': issues})

def owner_issues(request):
    owner_id = request.session.get('owner_id')
    if not owner_id:
        return redirect('ownerlogin')
        
    # Get all issues for hostels owned by this owner
    issues = IssueTicket.objects.filter(hostel__owner_id=owner_id).order_by('-created_at')
    
    status_filter = request.GET.get('status')
    if status_filter:
        issues = issues.filter(status=status_filter)
        
    return render(request, 'owner_issues.html', {'issues': issues})

def owner_reply_issue(request, issue_id):
    owner_id = request.session.get('owner_id')
    if not owner_id:
        return redirect('ownerlogin')
        
    if request.method == 'POST':
        issue = get_object_or_404(IssueTicket, id=issue_id, hostel__owner_id=owner_id)
        status = request.POST.get('status', 'Open')
        reply = request.POST.get('owner_reply', '').strip()
        
        issue.status = status
        issue.owner_reply = reply if reply else None
        issue.save()
        
    # preserve the status filter if any
    redirect_url = '/owner/issues/'
    if request.META.get('HTTP_REFERER'):
        redirect_url = request.META.get('HTTP_REFERER')
    return redirect(redirect_url)

# ---------------- CATERER DASHBOARD ----------------

def caterer_dashboard(request):
    caterer_id = request.session.get('caterer_id')
    if not caterer_id:
        return redirect('catererlogin')
        
    caterer = Caterer.objects.get(id=caterer_id)
    managed_messes = Mess.objects.filter(caterer=caterer)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'submit_pitch':
            hostel_id = request.POST.get('hostel_id')
            hostel = get_object_or_404(Hostel, id=hostel_id)
            proposal_text = request.POST.get('proposal_text')
            
            # Form Processing (Files)
            food_license = request.FILES.get('food_license')
            cleanliness_cert = request.FILES.get('cleanliness_certificate')
            
            # Check if proposal already exists
            if not CatererProposal.objects.filter(hostel=hostel, caterer=caterer).exists():
                CatererProposal.objects.create(
                    hostel=hostel,
                    caterer=caterer,
                    caterer_name=caterer.name,
                    caterer_contact=caterer.phone,
                    proposal_text=proposal_text,
                    food_license=food_license,
                    cleanliness_certificate=cleanliness_cert
                )
            return redirect('caterer_dashboard')
            
        elif action == 'update_menu':
            menu_id = request.POST.get('menu_id')
            items = request.POST.get('items')
            price = request.POST.get('price')
            
            menu_obj = get_object_or_404(MessMenu, id=menu_id, mess__caterer=caterer)
            if items:
                menu_obj.items = items
            if price:
                menu_obj.price = int(price)
            menu_obj.save()
            return redirect('caterer_dashboard')
            
    # Analytics
    total_sales = 0
    subs_count = 0
    
    for mess in managed_messes:
        revenue = MessTransaction.objects.filter(subscription__mess=mess, status='Success').aggregate(Sum('amount'))['amount__sum'] or 0
        total_sales += revenue
        subs_count += MessSubscription.objects.filter(mess=mess, status='Active').count()
        
    wastage_percent = random.randint(5, 15)
    
    # Discovery: Hostels without this Caterer's mess
    available_hostels = Hostel.objects.exclude(mess__caterer=caterer)
    proposals = CatererProposal.objects.filter(caterer=caterer)
    caterer_menus = MessMenu.objects.filter(mess__caterer=caterer).order_by('day_of_week', 'meal_type', 'food_type')
    
    return render(request, 'caterer_dashboard.html', {
        'caterer': caterer,
        'managed_messes': managed_messes,
        'total_sales': total_sales,
        'subs_count': subs_count,
        'wastage_percent': wastage_percent,
        'available_hostels': available_hostels,
        'proposals': proposals,
        'caterer_menus': caterer_menus
    })
