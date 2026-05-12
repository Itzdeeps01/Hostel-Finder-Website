from django.contrib import admin
from .models.hostel import Hostel
from .models.category import Category
from .models.user import User
from .models.booking import Booking
from .models.payment import Payment
from .models.login_detail import LoginDetail

class AdminP(admin.ModelAdmin):
    list_display = ['name','rent','category']


class AdminC(admin.ModelAdmin):
    list_display = ['name']


# Register your models here.
admin.site.register(Hostel,AdminP)
admin.site.register(Category)
admin.site.register(User)
admin.site.register(Booking)
admin.site.register(Payment)

class LoginDetailAdmin(admin.ModelAdmin):
    list_display = ('email_or_username', 'role', 'status', 'ip_address', 'timestamp')
    list_filter = ('role', 'status', 'timestamp')
    search_fields = ('email_or_username', 'ip_address')

admin.site.register(LoginDetail, LoginDetailAdmin)