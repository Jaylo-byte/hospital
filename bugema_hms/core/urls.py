from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('dash/', views.dashboard, name='home'),  # the main dashboard redirect
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('doctor-dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('patient-dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('pharmacy-dashboard/', views.pharmacy_dashboard, name='pharmacy_dashboard'),
    path('lab-dashboard/', views.lab_dashboard, name='lab_dashboard'),
    path('receptionist-dashboard/', views.receptionist_dashboard, name='receptionist_dashboard'),
]
