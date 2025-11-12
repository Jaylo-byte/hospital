from django.urls import path
from . import views

app_name = 'patients'

urlpatterns = [
    path('my-profile/', views.my_profile, name='my_profile'),
    path('my-profile/edit/', views.edit_profile, name='edit_profile'),
    path('all/', views.all_patients, name='all_patients'),
]
