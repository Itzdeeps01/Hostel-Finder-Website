from django.contrib import admin
from django.urls import path,include
from django.conf.urls.static import static
from. import settings
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('hostel.urls')),
    
    # PWA Routes
    path('manifest.json', TemplateView.as_view(template_name='manifest.json', content_type='application/json')),
    path('serviceWorker.js', TemplateView.as_view(template_name='serviceWorker.js', content_type='application/javascript')),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)