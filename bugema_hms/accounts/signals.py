from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

# Example: automatically create related profiles for certain roles
# Uncomment or adapt if you have a separate Patients app with PatientProfile model
# from patients.models import PatientProfile

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_related_profiles(sender, instance, created, **kwargs):
    """
    Signal to create related objects after a User is created.
    Currently set up for Patient role.
    """
    if created:
        if instance.role == 'patient':
            try:
                from patients.models import PatientProfile
                PatientProfile.objects.create(user=instance)
            except ImportError:
                # Patients app may not exist yet
                pass
