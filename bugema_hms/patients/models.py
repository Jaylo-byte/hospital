from django.db import models
from django.conf import settings


class PatientProfile(models.Model):
user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patient_profile')
dob = models.DateField(null=True, blank=True)
address = models.TextField(blank=True)
emergency_contact = models.CharField(max_length=100, blank=True)


def __str__(self):
return f"{self.user.get_full_name()}"


class MedicalRecord(models.Model):
patient = models.ForeignKey(PatientProfile, on_delete=models.CASCADE, related_name='records')
created = models.DateTimeField(auto_now_add=True)
note = models.TextField()
diagnosis = models.CharField(max_length=255, blank=True)
created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)


def __str__(self):
return f"Record {self.id} - {self.patient}"