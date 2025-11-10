from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Custom user model for Bugema University Hospital Management System.
    Includes roles, phone number, and optional avatar.
    """

    # Define roles
    PATIENT = 'patient'
    DOCTOR = 'doctor'
    RECEPTIONIST = 'receptionist'
    LAB = 'lab'
    PHARMACIST = 'pharmacist'
    ADMIN = 'admin'

    ROLE_CHOICES = [
        (PATIENT, 'Patient'),
        (DOCTOR, 'Doctor'),
        (RECEPTIONIST, 'Receptionist'),
        (LAB, 'Lab Technician'),
        (PHARMACIST, 'Pharmacist'),
        (ADMIN, 'Admin'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=PATIENT,
        help_text=_("Role of the user in the hospital system")
    )

    phone = models.CharField(
        _('phone number'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_("Optional contact phone number")
    )

    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        help_text=_("Optional profile picture")
    )

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"

    # Helper methods
    def is_patient(self):
        return self.role == self.PATIENT

    def is_doctor(self):
        return self.role == self.DOCTOR

    def is_receptionist(self):
        return self.role == self.RECEPTIONIST
