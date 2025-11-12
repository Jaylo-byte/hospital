from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Core / Dashboard
    path('', include('core.urls')),  # Homepage + dashboards

    # Authentication
    path('accounts/', include('accounts.urls')),

    # Functional Modules
    path('appointments/', include('appointments.urls')),
    path('billing/', include('billing.urls')),
    path('patients/', include('patients.urls')),
    path('admissions/', include('admissions.urls')),
    path('laboratory/', include('laboratory.urls')),
    path('pharmacy/', include('pharmacy.urls')),
    path('notifications/', include('notifications.urls')),
]

# Serve static and media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
