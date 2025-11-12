from django.contrib import admin
from .models import Bed, Admission, Ward



@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = ('name', 'ward_type', 'capacity')
    search_fields = ('name',)

@admin.register(Bed)
class BedAdmin(admin.ModelAdmin):
    list_display = ('ward', 'bed_number', 'is_occupied')
    list_filter = ('ward', 'is_occupied')
    search_fields = ('bed_number',)

@admin.register(Admission)
class AdmissionAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'bed', 'doctor', 'admission_date', 'discharge_date', 'is_discharged')
    list_filter = ('is_discharged', 'admission_date')
    search_fields = ('patient__user__username', 'patient__user__first_name', 'patient__user__last_name')
