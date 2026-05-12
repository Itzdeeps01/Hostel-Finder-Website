from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.dispatch import receiver
from .models.login_detail import LoginDetail

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ip = get_client_ip(request) if request else None
    LoginDetail.objects.create(
        email_or_username=user.username,
        role='Admin',
        ip_address=ip,
        status='Success'
    )

@receiver(user_login_failed)
def log_user_login_failed(sender, credentials, request, **kwargs):
    ip = get_client_ip(request) if request else None
    username = credentials.get('username', '')
    LoginDetail.objects.create(
        email_or_username=username,
        role='Admin',
        ip_address=ip,
        status='Failed'
    )
