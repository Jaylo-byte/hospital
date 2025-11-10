from django.urls import path, include
from . import views

from django.contrib import admin



app_name = 'accounts'

urlpatterns = [

   
    # Registration page
    path('register/', views.RegisterView.as_view(), name='register'),
    
    # Login page
    path('login/', views.LoginView.as_view(), name='login'),
    
    # Logout action
    path('logout/', views.logout_view, name='logout'),
    
    # Profile view
    path('profile/', views.ProfileView.as_view(), name='profile'),
    
    # Profile edit
    path('profile/edit/', views.ProfileEditView.as_view(), name='profile_edit'),
]
