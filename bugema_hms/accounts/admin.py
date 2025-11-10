from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
from django.utils.translation import gettext_lazy as _

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Admin configuration for the custom User model.
    Extends Django's default UserAdmin to include role, phone, and avatar.
    """

    # Organize fields in the admin form
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'phone', 'avatar')}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Role'), {'fields': ('role',)}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    # Fields for user creation form
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'first_name', 'last_name', 'email', 'role', 'password1', 'password2'),
        }),
    )

    # List display columns in admin user list
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    
    # Filters in the user list
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active', 'groups')
    
    # Search fields
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone')
    
    # Default ordering
    ordering = ('username',)
