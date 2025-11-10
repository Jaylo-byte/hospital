from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    # List all appointments
    path('', views.AppointmentListView.as_view(), name='list'),

    # Book new appointment
    path('book/', views.AppointmentCreateView.as_view(), name='book'),

    # View appointment details
    path('<int:pk>/', views.AppointmentDetailView.as_view(), name='detail'),

    # Edit an existing appointment
    path('<int:pk>/edit/', views.AppointmentUpdateView.as_view(), name='edit'),

    # Cancel appointment
    path('<int:pk>/cancel/', views.AppointmentCancelView.as_view(), name='cancel'),
]
