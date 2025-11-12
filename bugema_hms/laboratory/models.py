from django.db import models
from django.conf import settings
from django.utils import timezone

# Adjust imports to match your patient/admissions model names.
# Here we assume:
# - patients app has PatientProfile model referenced as patients.models.PatientProfile
# - admissions app has Admission model at admissions.models.Admission

try:
    from patients.models import PatientProfile
except Exception:
    PatientProfile = None  # fallback; adjust import later if needed

try:
    from admissions.models import Admission
except Exception:
    Admission = None

STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('in_progress', 'In Progress'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
]


class LabTestType(models.Model):
    """
    Optional: catalog of test types with suggested price.
    """
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=50, blank=True)
    suggested_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.name


class LabTestRequest(models.Model):
    """
    Lab test request created by a doctor/receptionist for a patient.
    It can optionally be linked to an Admission if the patient is admitted.
    """
    patient = models.ForeignKey(
        PatientProfile,
        on_delete=models.CASCADE,
        related_name='lab_requests'
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='lab_requests_made'
    )
    admission = models.ForeignKey(
        'admissions.Admission',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lab_requests'
    )
    test_type = models.ForeignKey(
        LabTestType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lab_requests'
    )
    test_name = models.CharField(max_length=255)  # fallback when no test_type
    notes = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    date_requested = models.DateTimeField(auto_now_add=True)
    date_completed = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-date_requested']

    def __str__(self):
        return f"{self.test_name} for {self.patient.user.get_full_name()} ({self.status})"

    def set_price_from_type(self):
        if self.test_type:
            self.price = self.test_type.suggested_price

    def mark_completed(self):
        self.status = 'completed'
        self.date_completed = timezone.now()
        self.save()


class LabResult(models.Model):
    """
    Stores the textual result and optional file(s) for a completed test.
    """
    lab_request = models.OneToOneField(LabTestRequest, on_delete=models.CASCADE, related_name='result')
    result_text = models.TextField(blank=True)
    result_file = models.FileField(upload_to='lab_results/', null=True, blank=True)
    entered_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    entered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Result for {self.lab_request}"


