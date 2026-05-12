from django.urls import path
from .views import SearchHostels

from .views import (
    index, Signup, Login, hostel_detail,
    OwnerSignup, OwnerLogin,
    owner_dashboard, add_hostel,
    owner_hostels, owner_users, owner_bookings,
    ownerindex, add_category, hostels,
    book_hostel, my_bookings, update_booking_status,
    user_profile, owner_profile, logout_view,
    offers, contact_us, about_us, make_payment,
    payment_success, contact_owner, hostel_search,
    chat_api, view_admission_form,
    room_details, schedule_meeting, raise_issue,
    owner_rooms, tenant_records,
    download_receipt, download_admission_form, download_consent_form,
    owner_transactions, evict_tenant,
    user_notifications, owner_notifications, mark_notification_read,
    caterer_pitch, owner_mess_management, user_mess_dashboard,
    subscribe_mess, make_mess_payment,
    my_issues, owner_issues, owner_reply_issue,
    CatererSignup, CatererLogin, caterer_dashboard
)

urlpatterns = [
    path('', index, name='homepage'),
    path('offers/', offers, name='offers'),
    path('contact-us/', contact_us, name='contact_us'),
    path('about-us/', about_us, name='about_us'),
    path('login/', Login.as_view(), name='login'),
    path('signup/', Signup.as_view(), name='signup'),
    path('logout/', logout_view, name='logout'),
    path('profile/user/', user_profile, name='user_profile'),
    path('profile/owner/', owner_profile, name='owner_profile'),


    # USER
    path('hostels/', hostels, name='hostels'),
    path('hostel/<int:id>/', hostel_detail, name='hostel_detail'),
    path('book-hostel/<int:hostel_id>/', book_hostel, name='book_hostel'),
    path('my-bookings/', my_bookings, name='my_bookings'),
    path('payment/<int:booking_id>/', make_payment, name='make_payment'),
    path('payment/success/', payment_success, name='payment_success'),
    path('booking/room/<int:booking_id>/', room_details, name='room_details'),
    path('booking/meeting/<int:booking_id>/', schedule_meeting, name='schedule_meeting'),
    path('booking/issue/<int:booking_id>/', raise_issue, name='raise_issue'),
    path("search/", SearchHostels.as_view(), name="search_hostels"),
    path('booking/receipt/<int:booking_id>/', download_receipt, name='download_receipt'),
    path('booking/admission-form/<int:booking_id>/', download_admission_form, name='download_admission_form'),
    path('booking/consent-form/<int:booking_id>/', download_consent_form, name='download_consent_form'),

    # OWNER
    path('ownersignup/', OwnerSignup.as_view(), name='ownersignup'),
    path('ownerlogin/', OwnerLogin.as_view(), name='ownerlogin'),
    path('ownerindex/', ownerindex, name='ownerindex'),
    path('dashboard/', owner_dashboard, name='owner_dashboard'),
    path('addhostel/', add_hostel, name='add_hostel'),
    path('owner/hostels/', owner_hostels, name='owner_hostels'),
    path('owner/rooms/', owner_rooms, name='owner_rooms'),
    path('owner/tenants/', tenant_records, name='tenant_records'),
    path('bookings/', owner_bookings, name='owner_bookings'),
    path('booking/status/<int:booking_id>/<str:status>/', update_booking_status, name='update_booking_status'),
    path('booking/view-form/<int:booking_id>/', view_admission_form, name='view_admission_form'),
    path('users/', owner_users, name='owner_users'),
    path('transactions/', owner_transactions, name='owner_transactions'),
    path('evict/<int:booking_id>/', evict_tenant, name='evict_tenant'),
    path('add-category/', add_category, name='add_category'),
    path('contact-owner/<int:hostel_id>/', contact_owner, name='contact_owner'),
    path('search/', hostel_search, name='hostel_search'),
    path('api/chat/', chat_api, name='chat_api'),
    
    # NOTIFICATIONS
    path('user/notifications/', user_notifications, name='user_notifications'),
    path('owner/notifications/', owner_notifications, name='owner_notifications'),
    path('notifications/mark-read/<int:notification_id>/', mark_notification_read, name='mark_notification_read'),
    
    # MESS SYSTEM
    path('caterers/pitch/', caterer_pitch, name='caterer_pitch'),
    path('owner/mess/', owner_mess_management, name='owner_mess_management'),
    path('user/my-mess/', user_mess_dashboard, name='user_mess_dashboard'),
    path('mess/subscribe/<int:hostel_id>/', subscribe_mess, name='subscribe_mess'),
    path('mess/pay/<int:sub_id>/', make_mess_payment, name='make_mess_payment'),
    
    # ISSUES
    path('user/issues/', my_issues, name='my_issues'),
    path('owner/issues/', owner_issues, name='owner_issues'),
    path('owner/issues/reply/<int:issue_id>/', owner_reply_issue, name='owner_reply_issue'),
    
    # CATERER
    path('caterersignup/', CatererSignup.as_view(), name='caterersignup'),
    path('catererlogin/', CatererLogin.as_view(), name='catererlogin'),
    path('caterer/dashboard/', caterer_dashboard, name='caterer_dashboard'),
]
