from django.urls import path
from . import views

app_name = 'laboratory'

urlpatterns = [
    path('', views.list_lab_requests, name='list'),
    path('create/', views.create_lab_request, name='create'),
    path('<int:pk>/', views.lab_request_detail, name='detail'),
    path('<int:pk>/result/', views.enter_result, name='enter_result'),
]
