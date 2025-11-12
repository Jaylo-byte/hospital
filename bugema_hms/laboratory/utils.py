from decimal import Decimal
from django.db import transaction
from django.shortcuts import get_object_or_404

# Try to import billing models - adjust path if your billing app uses different class names
try:
    from billing.models import Invoice, InvoiceItem
except Exception:
    Invoice = None
    InvoiceItem = None

# Notifications helper (if notifications app exists)
try:
    from notifications.utils import notify_user
except Exception:
    def notify_user(user, title, message):
        # fallback: do nothing
        return None


def ensure_invoice_for_lab_request(lab_request):
    """
    Ensure there's an Invoice for the lab_request -> either linked to admission.invoice,
    or create a standalone Invoice for the patient.
    Returns invoice.
    """
    # If invoice exists via admission (admission.invoice) use it
    admission = getattr(lab_request, 'admission', None)
    if admission and hasattr(admission, 'invoice'):
        return admission.invoice

    # If lab_request already has invoice via previous process (not modelled directly), no direct link.
    # We'll create a new Invoice for patient (appointment=None) and return it.
    if Invoice is None:
        return None

    with transaction.atomic():
        # Create invoice tied to patient (use PatientProfile or user depending on billing model)
        # Check Invoice.patient field type (assume earlier invoice expects a user or patient profile).
        invoice = Invoice.objects.create(
            appointment=None,
            patient=lab_request.patient if hasattr(lab_request.patient, 'id') and Invoice._meta.get_field('patient').related_model == lab_request.patient.__class__ else getattr(lab_request.patient, 'user', None),
            doctor=lab_request.requested_by,
            total_amount=Decimal('0.00'),
            payment_status='pending'
        )
        return invoice


def add_lab_item_to_invoice(lab_request, invoice=None):
    """
    Adds an InvoiceItem for the lab_request to the invoice (or creates/finds invoice).
    """
    if InvoiceItem is None:
        return None

    if invoice is None:
        invoice = ensure_invoice_for_lab_request(lab_request)
        if invoice is None:
            return None

    # Create an invoice item
    description = f"Lab Test: {lab_request.test_name} (Request #{lab_request.pk})"
    price = Decimal(lab_request.price or 0)
    item = InvoiceItem.objects.create(
        invoice=invoice,
        description=description,
        item_type='lab',
        quantity=1,
        unit_price=price
    )
    invoice.calculate_total()
    return item


def notify_lab_completed(lab_request):
    """
    Notify the requesting doctor and patient that the result is ready.
    """
    try:
        patient_user = getattr(lab_request.patient, 'user', None)
        if lab_request.requested_by:
            notify_user(lab_request.requested_by, "Lab Result Ready", f"Result for {lab_request.test_name} (Patient {lab_request.patient.user.get_full_name()}) is ready.")
        if patient_user:
            notify_user(patient_user, "Your Lab Result is Ready", f"Your test {lab_request.test_name} is completed. Please login to view the result.")
    except Exception:
        pass
