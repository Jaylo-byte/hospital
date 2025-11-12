from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import Admission, Bed
from .utils import generate_initial_bed_invoice, finalize_on_discharge

@receiver(post_save, sender=Admission)
def on_admission_saved(sender, instance: Admission, created, **kwargs):
    # On create: mark bed occupied and create initial invoice
    if created:
        if instance.bed:
            instance.bed.is_occupied = True
            instance.bed.save()
        # create invoice / invoice item for bed
        try:
            generate_initial_bed_invoice(instance)
        except Exception:
            # swallow or log in production
            pass

@receiver(pre_save, sender=Admission)
def on_admission_pre_save(sender, instance: Admission, **kwargs):
    """
    Detect discharge (is_discharged toggled True or discharge_date set) and finalize charges.
    We'll check existing object and compare.
    """
    if not instance.pk:
        return  # new object, handled in post_save

    try:
        old = Admission.objects.get(pk=instance.pk)
    except Admission.DoesNotExist:
        return

    # if previously not discharged and now discharged => finalize
    was_discharged = old.is_discharged
    will_discharge = instance.is_discharged or (instance.discharge_date is not None)

    if (not was_discharged) and will_discharge:
        try:
            finalize_on_discharge(instance)
        except Exception:
            pass


