from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import LabTestRequest
from .utils import add_lab_item_to_invoice, notify_lab_completed

@receiver(post_save, sender=LabTestRequest)
def on_lab_request_saved(sender, instance: LabTestRequest, created, **kwargs):
    # when a new test is requested, set price from type and add invoice item
    if created:
        try:
            instance.set_price_from_type()
            instance.save()
            add_lab_item_to_invoice(instance)
        except Exception:
            pass

@receiver(post_save, sender=LabTestRequest)
def on_lab_request_completed(sender, instance: LabTestRequest, **kwargs):
    # when status becomes completed, notify requester & patient
    if instance.status == 'completed':
        try:
            notify_lab_completed(instance)
        except Exception:
            pass
