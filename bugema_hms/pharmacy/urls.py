from django.urls import path
from . import views

app_name = 'pharmacy'

urlpatterns = [
    path('medicines/', views.medicine_list, name='medicine_list'),
    path('medicines/add/', views.add_medicine, name='add_medicine'),
    path('prescriptions/', views.prescription_list, name='prescription_list'),
    path('prescribe/', views.prescribe_medicine, name='prescribe_medicine'),
    path('dispense/<int:pk>/', views.dispense_medicine, name='dispense_medicine'),
]
