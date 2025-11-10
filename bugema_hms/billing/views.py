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
