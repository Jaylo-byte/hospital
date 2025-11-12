from django.db import models
from django.conf import settings
from patients.models import PatientProfile
from billing.models import Invoice

class Medicine(models.Model):
    CATEGORY_CHOICES = [
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('syrup', 'Syrup'),
        ('injection', 'Injection'),
        ('other', 'Other'),
    ]
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    quantity = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    expiry_date = models.DateField()
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def is_low_stock(self):
        return self.quantity <= 10

    def total_value(self):
        return self.price * self.quantity


class Prescription(models.Model):
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    prescribed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    dosage = models.CharField(max_length=100)
    quantity_prescribed = models.PositiveIntegerField()
    date_prescribed = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.medicine.name} for {self.patient.user.username}"


class DispenseRecord(models.Model):
    prescription = models.OneToOneField(Prescription, on_delete=models.CASCADE)
    dispensed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='dispensed_by')
    quantity_dispensed = models.PositiveIntegerField()
    date_dispensed = models.DateTimeField(auto_now_add=True)
    billed_invoice = models.ForeignKey(Invoice, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Dispensed {self.prescription.medicine.name} to {self.prescription.patient.user.username}"
