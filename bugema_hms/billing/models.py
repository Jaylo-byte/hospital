from django.db import models
from django.conf import settings
from appointments.models import Appointment
from django.db.models.signals import post_save
from django.dispatch import receiver


class Invoice(models.Model):
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]

    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='invoice')
    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='invoices')
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='doctor_invoices')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Invoice #{self.id} - {self.patient.get_full_name()} - {self.payment_status}"

    def calculate_total(self):
        """Calculate total from all items."""
        total = sum(item.subtotal() for item in self.items.all())
        self.total_amount = total
        self.save()
        return total


class InvoiceItem(models.Model):
    ITEM_TYPE = [
        ('medicine', 'Medicine'),
        ('lab', 'Lab Test'),
        ('service', 'Service'),
        ('other', 'Other'),
    ]

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    description = models.CharField(max_length=200)
    item_type = models.CharField(max_length=20, choices=ITEM_TYPE, default='other')
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.description} ({self.quantity} × {self.unit_price})"


class Payment(models.Model):
    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('mobile_money', 'Mobile Money'),
        ('card', 'Card'),
    ]

    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.payment_method} - {self.amount_paid} ({self.invoice})"

# --- Signal: Create Invoice automatically when Appointment is completed ---
@receiver(post_save, sender=Appointment)
def create_invoice_for_completed_appointment(sender, instance, created, **kwargs):
    """
    Automatically create an invoice when an appointment is marked as 'completed'
    and doesn't already have one.
    """
    if not created and instance.status == 'completed':
        if not hasattr(instance, 'invoice'):
            Invoice.objects.create(
                appointment=instance,
                patient=instance.patient,
                doctor=instance.doctor,
                total_amount=0
            )