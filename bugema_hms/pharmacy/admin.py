from django.contrib import admin
from .models import Medicine, Prescription, DispenseRecord

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'quantity', 'price', 'expiry_date', 'is_low_stock')
    search_fields = ('name', 'category')

@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('patient', 'medicine', 'prescribed_by', 'date_prescribed')
    search_fields = ('patient__user__username', 'medicine__name')

@admin.register(DispenseRecord)
class DispenseAdmin(admin.ModelAdmin):
    list_display = ('prescription', 'dispensed_by', 'quantity_dispensed', 'date_dispensed')
