from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Invoice
from .forms import PaymentForm
from .models import Invoice, InvoiceItem
from .forms import InvoiceItemForm



@login_required
def invoice_list(request):
    if request.user.role == 'admin':
        invoices = Invoice.objects.all()
    elif request.user.role == 'doctor':
        invoices = Invoice.objects.filter(doctor=request.user)
    else:
        invoices = Invoice.objects.filter(patient=request.user)
    return render(request, 'billing/invoice_list.html', {'invoices': invoices})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    payments = invoice.payments.all()
    return render(request, 'billing/invoice_detail.html', {'invoice': invoice, 'payments': payments})


@login_required
def make_payment(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.invoice = invoice
            payment.save()

            total_paid = sum(p.amount_paid for p in invoice.payments.all())
            if total_paid >= invoice.total_amount:
                invoice.payment_status = 'paid'
            else:
                invoice.payment_status = 'pending'
            invoice.save()

            messages.success(request, "Payment recorded successfully.")
            return redirect('billing:invoice_detail', pk=invoice.pk)
    else:
        form = PaymentForm()
    return render(request, 'billing/make_payment.html', {'form': form, 'invoice': invoice})


@login_required
def add_invoice_item(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    if request.method == 'POST':
        form = InvoiceItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.invoice = invoice
            item.save()
            invoice.calculate_total()
            messages.success(request, "Item added successfully.")
            return redirect('billing:invoice_detail', pk=invoice.id)
    else:
        form = InvoiceItemForm()
    return render(request, 'billing/add_item.html', {'form': form, 'invoice': invoice})

from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from django.utils import timezone
from io import BytesIO


@login_required
def download_invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header
    p.setFont("Helvetica-Bold", 16)
    p.drawString(200, height - 50, "Bugema University Hospital")
    p.setFont("Helvetica", 10)
    p.drawString(230, height - 65, "Hospital Management System")

    p.setStrokeColor(colors.grey)
    p.line(40, height - 70, width - 40, height - 70)

    # Invoice Info
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, height - 100, f"Invoice ID: #{invoice.id}")
    p.drawString(50, height - 115, f"Date: {timezone.now().strftime('%Y-%m-%d %H:%M')}")
    p.drawString(50, height - 130, f"Patient: {invoice.patient.get_full_name()}")
    p.drawString(50, height - 145, f"Doctor: {invoice.doctor.get_full_name()}")

    # Table Header
    p.setFont("Helvetica-Bold", 11)
    y = height - 180
    p.drawString(50, y, "Description")
    p.drawString(250, y, "Type")
    p.drawString(350, y, "Qty")
    p.drawString(400, y, "Price")
    p.drawString(470, y, "Total")

    y -= 15
    p.setLineWidth(0.3)
    p.line(50, y, 550, y)

    # Table Rows
    p.setFont("Helvetica", 10)
    y -= 15
    for item in invoice.items.all():
        p.drawString(50, y, item.description[:25])
        p.drawString(250, y, item.get_item_type_display())
        p.drawString(355, y, str(item.quantity))
        p.drawString(400, y, f"${item.unit_price}")
        p.drawString(470, y, f"${item.subtotal()}")
        y -= 15
        if y < 100:  # new page if needed
            p.showPage()
            y = height - 100

    # Totals
    p.setFont("Helvetica-Bold", 11)
    p.drawString(400, y - 10, "Total:")
    p.drawString(470, y - 10, f"${invoice.total_amount}")

    # Payment Status
    y -= 40
    p.setFont("Helvetica", 10)
    p.drawString(50, y, f"Payment Status: {invoice.get_payment_status_display()}")

    # Footer
    p.setFont("Helvetica-Oblique", 9)
    p.drawString(200, 50, "Thank you for choosing Bugema University Hospital.")
    p.showPage()
    p.save()

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename=invoice_{invoice.id}.pdf'
    response.write(pdf)
    return response

