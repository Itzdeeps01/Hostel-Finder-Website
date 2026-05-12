from .models.user import User
from .models.owner import Owner

def current_user_context(request):
    context = {}
    user_id = request.session.get('user_id')
    owner_id = request.session.get('owner_id')
    
    if user_id:
        try:
            context['current_user'] = User.objects.get(id=user_id)
        except User.DoesNotExist:
            pass
            
    if owner_id:
        try:
            context['current_owner'] = Owner.objects.get(id=owner_id)
        except Owner.DoesNotExist:
            pass
            
    return context
