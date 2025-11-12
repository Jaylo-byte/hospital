from django.db import models
from django.contrib.auth.models import AbstractUser

def user_avatar_path(instance, filename):
    """
    Upload avatar to MEDIA_ROOT/avatars/user_<id>/<filename>
    """
    return f'avatars/user_{instance.id}/{filename}'

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
        ('receptionist', 'Receptionist'),
        ('lab', 'Lab'),
        ('pharmacist', 'Pharmacist'),
        ('nurse', 'Nurse'),
    ]

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    avatar = models.ImageField(upload_to=user_avatar_path, null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

    # Role helper methods
    def is_patient(self):
        return self.role == 'patient'

    def is_doctor(self):
        return self.role == 'doctor'

    def is_receptionist(self):
        return self.role == 'receptionist'

    def is_admin(self):
        return self.role == 'admin'

    def is_lab(self):
        return self.role == 'lab'

    def is_pharmacist(self):
        return self.role == 'pharmacist'

    