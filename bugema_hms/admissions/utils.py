from decimal import Decimal
from django.utils import timezone
from billing.models import Invoice, InvoiceItem  # adjust if different
from django.db import transaction

def generate_initial_bed_invoice(admission):
    """
    Create an invoice with a bed-charge item when an admission is created.
    If invoice exists, do nothing.
    """
    if hasattr(admission, 'invoice'):
        return admission.invoice

    # Ensure atomicity
    with transaction.atomic():
        invoice = Invoice.objects.create(
            appointment=None,  # not tied to an appointment
            patient=admission.patient.user,  # adjust: earlier Invoice.patient used PatientProfile; check consistency
            doctor=admission.doctor or None,
            total_amount=Decimal('0.00'),
            payment_status='pending'
        )

        description = f"Bed charges (admission #{admission.pk}) - rate {admission.bed_daily_rate}"
        unit_price = Decimal(admission.bed_daily_rate or 0)
        InvoiceItem.objects.create(
            invoice=invoice,
            description=description,
            item_type='service',
            quantity=admission.days_admitted(),
            unit_price=unit_price
        )

        invoice.calculate_total()
        return invoice


def finalize_on_discharge(admission):
    """
    Called when patient is discharged: update bed to free, update final bed charge,
    and ensure invoice total reflects final days.
    """
    with transaction.atomic():
        # free the bed
        if admission.bed:
            admission.bed.is_occupied = False
            admission.bed.save()

        # update invoice item to reflect final days
        invoice = getattr(admission, 'invoice', None)
        if invoice:
            # Look for bed-related items and update quantity
            bed_items = invoice.items.filter(item_type='service', description__icontains=f"admission #{admission.pk}")
            for item in bed_items:
                item.quantity = admission.days_admitted()
                item.unit_price = item.unit_price  # unchanged
                item.save()
            invoice.calculate_total()
