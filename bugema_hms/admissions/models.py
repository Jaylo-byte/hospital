from django.db import models
from django.conf import settings
from patients.models import PatientProfile
from accounts.models import User
from django.utils import timezone

# Link to PatientProfile (from patients app). Adjust import if different.
class Ward(models.Model):
    name = models.CharField(max_length=100)
    ward_type = models.CharField(max_length=50, choices=[
        ('General', 'General'), ('Private', 'Private'), ('ICU', 'ICU')
    ], default='General')
    capacity = models.PositiveIntegerField(default=10)

    def __str__(self):
        return f"{self.name} ({self.ward_type})"


class Bed(models.Model):
    ward = models.ForeignKey(Ward, on_delete=models.CASCADE, related_name='beds')
    bed_number = models.CharField(max_length=20)
    is_occupied = models.BooleanField(default=False)

    class Meta:
        unique_together = ('ward', 'bed_number')

    def __str__(self):
        return f"{self.ward.name} - Bed {self.bed_number}"


class Admission(models.Model):
    # patient is PatientProfile if you used that; adjust to your model path
    from patients.models import PatientProfile
    patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE, related_name='admissions')

    # assign doctor (User with role doctor)
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                               limit_choices_to={'role': 'doctor'}, related_name='admissions')

    bed = models.ForeignKey(Bed, on_delete=models.SET_NULL, null=True, blank=True, related_name='admissions')

    admission_date = models.DateTimeField(auto_now_add=True)
    discharge_date = models.DateTimeField(null=True, blank=True)
    diagnosis = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    is_discharged = models.BooleanField(default=False)

    # optional daily rate snapshot (can be set on admit)
    bed_daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Admission #{self.pk} - {self.patient.user.get_full_name()}"

    def days_admitted(self):
        end = self.discharge_date or timezone.now()
        delta = end.date() - self.admission_date.date()
        return max(delta.days, 0) + 1  # at least 1 day

    def total_bed_charge(self):
        return self.days_admitted() * float(self.bed_daily_rate or 0)

