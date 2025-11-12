from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Medicine, Prescription, DispenseRecord
from .forms import MedicineForm, PrescriptionForm, DispenseForm
from billing.models import Invoice

@login_required
def medicine_list(request):
    medicines = Medicine.objects.all()
    return render(request, 'pharmacy/medicine_list.html', {'medicines': medicines})


@login_required
def add_medicine(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Medicine added successfully!')
            return redirect('pharmacy:medicine_list')
    else:
        form = MedicineForm()
    return render(request, 'pharmacy/add_medicine.html', {'form': form})


@login_required
def prescribe_medicine(request):
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Prescription recorded successfully!')
            return redirect('pharmacy:prescription_list')
    else:
        form = PrescriptionForm()
    return render(request, 'pharmacy/prescribe_medicine.html', {'form': form})


@login_required
def prescription_list(request):
    prescriptions = Prescription.objects.select_related('patient', 'medicine')
    return render(request, 'pharmacy/prescription_list.html', {'prescriptions': prescriptions})


@login_required
def dispense_medicine(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    if request.method == 'POST':
        form = DispenseForm(request.POST)
        if form.is_valid():
            dispense = form.save(commit=False)
            dispense.prescription = prescription
            dispense.dispensed_by = request.user
            dispense.save()

            # Update medicine quantity
            prescription.medicine.quantity -= dispense.quantity_dispensed
            prescription.medicine.save()

            # Create billing record
            invoice = Invoice.objects.create(
                patient=prescription.patient,
                amount=prescription.medicine.price * dispense.quantity_dispensed,
                status='pending',
                description=f"Medicine: {prescription.medicine.name}"
            )
            dispense.billed_invoice = invoice
            dispense.save()

            messages.success(request, 'Medicine dispensed and billed successfully!')
            return redirect('pharmacy:prescription_list')
    else:
        form = DispenseForm(initial={'prescription': prescription})
    return render(request, 'pharmacy/dispense_medicine.html', {'form': form, 'prescription': prescription})
