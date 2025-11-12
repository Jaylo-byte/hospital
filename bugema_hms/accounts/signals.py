# accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_related_profiles(sender, instance, created, **kwargs):
    """
    Signal to create related objects after a User is created.
    Only creates PatientProfile for users with role='patient'.
    """
    if created and instance.role == 'patient':
        try:
            from patients.models import PatientProfile
            # Check if a profile already exists to avoid UNIQUE constraint error
            if not hasattr(instance, 'patient_profile'):
                PatientProfile.objects.create(user=instance)
        except ImportError:
            # Patients app may not exist yet or models not ready
            pass
