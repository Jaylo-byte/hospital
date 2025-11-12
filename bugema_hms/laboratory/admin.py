from django.contrib import admin
from .models import LabTestType, LabTestRequest, LabResult

@admin.register(LabTestType)
class LabTestTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'suggested_price')
    search_fields = ('name', 'code')

@admin.register(LabTestRequest)
class LabTestRequestAdmin(admin.ModelAdmin):
    list_display = ('test_name', 'patient', 'status', 'date_requested', 'date_completed')
    list_filter = ('status', 'date_requested')
    search_fields = ('test_name', 'patient__user__first_name', 'patient__user__last_name')

@admin.register(LabResult)
class LabResultAdmin(admin.ModelAdmin):
    list_display = ('lab_request', 'entered_by', 'entered_at')
    search_fields = ('lab_request__test_name',)
