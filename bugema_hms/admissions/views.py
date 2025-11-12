from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Admission, Bed, Ward
from .forms import AdmissionForm
from accounts.decorators import allowed_roles
from notifications.models import Notification
from accounts.models import User

# -----------------------------------
# List all admissions (Admin, Receptionist, Doctor)
# -----------------------------------
@login_required
@allowed_roles(['admin', 'receptionist', 'doctor'])
def admissions_list(request):
    admissions = Admission.objects.all()
    return render(request, 'admissions/admissions_list.html', {'admissions': admissions})

# -----------------------------------
# List admissions for logged-in patient
# -----------------------------------
@login_required
def my_admissions(request):
    admissions = Admission.objects.filter(patient__user=request.user)
    return render(request, 'admissions/admissions_list.html', {'admissions': admissions})

# -----------------------------------
# Create a new admission (Admin, Receptionist)
# -----------------------------------
@login_required
@allowed_roles(['admin', 'receptionist'])
def admission_create(request):
    if request.method == 'POST':
        form = AdmissionForm(request.POST)
        if form.is_valid():
            admission = form.save()

            # Send notification to patient
            Notification.objects.create(
                recipient=admission.patient.user,
                title="New Admission",
                message=f"You have been admitted to {admission.ward.name} in the hospital.",
            )

            return redirect('admissions:detail', pk=admission.pk)
    else:
        form = AdmissionForm()
    return render(request, 'admissions/admission_form.html', {'form': form})

# -----------------------------------
# View admission details
# -----------------------------------
@login_required
def admission_detail(request, pk):
    admission = get_object_or_404(Admission, pk=pk)
    
    # Restrict patient to their own admissions
    if request.user.role == 'patient' and admission.patient.user != request.user:
        return redirect('core:dashboard')
    
    return render(request, 'admissions/admission_detail.html', {'admission': admission})

# -----------------------------------
# Discharge a patient (Admin, Doctor, Receptionist)
# -----------------------------------
@login_required
@allowed_roles(['admin', 'doctor', 'receptionist'])
def discharge_patient(request, pk):
    admission = get_object_or_404(Admission, pk=pk)
    if request.method == 'POST':
        admission.is_discharged = True
        admission.discharge_date = admission.discharge_date or timezone.now()
        admission.save()

        # Send notification to patient
        Notification.objects.create(
            recipient=admission.patient.user,
            title="Discharged",
            message=f"You have been discharged from {admission.ward.name}.",
        )

        return redirect('admissions:detail', pk=admission.pk)
    return render(request, 'admissions/discharge_confirm.html', {'admission': admission})
