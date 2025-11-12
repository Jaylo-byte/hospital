from django.contrib import admin

from django.contrib import admin
from .models import PatientProfile

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'blood_group', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone_number')
