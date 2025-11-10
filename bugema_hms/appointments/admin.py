from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Appointment model.
    Allows easy filtering, searching, and status updates.
    """
    list_display = (
        'patient', 
        'doctor', 
        'date', 
        'time', 
        'status', 
        'created_at'
    )
    
    list_filter = (
        'status', 
        'doctor', 
        'date'
    )
    
    search_fields = (
        'patient__username', 
        'patient__first_name', 
        'patient__last_name', 
        'doctor__username', 
        'doctor__first_name', 
        'doctor__last_name'
    )
    
    ordering = ('-date', '-time')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {
            'fields': ('patient', 'doctor', 'date', 'time', 'reason', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
