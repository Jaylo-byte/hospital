from django import forms
from .models import Medicine, Prescription, DispenseRecord

class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ['name', 'category', 'description', 'quantity', 'price', 'expiry_date']


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient', 'medicine', 'dosage', 'quantity_prescribed', 'notes']


class DispenseForm(forms.ModelForm):
    class Meta:
        model = DispenseRecord
        fields = ['prescription', 'quantity_dispensed']
