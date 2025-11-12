from django.urls import path
from . import views

app_name = 'admissions'

urlpatterns = [
    path('', views.admissions_list, name='list'),
    path('mine/', views.my_admissions, name='mine'),
    path('create/', views.admission_create, name='create'),
    path('<int:pk>/', views.admission_detail, name='detail'),
    path('<int:pk>/discharge/', views.discharge_patient, name='discharge'),
]
