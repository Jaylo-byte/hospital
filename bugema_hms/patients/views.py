from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import PatientProfile
from .forms import PatientProfileForm
from accounts.decorators import allowed_roles

@login_required
def my_profile(request):
    profile = request.user.patient_profile
    return render(request, 'patients/my_profile.html', {'profile': profile})

@login_required
def edit_profile(request):
    profile = request.user.patient_profile
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('patients:my_profile')
    else:
        form = PatientProfileForm(instance=profile)
    return render(request, 'patients/edit_profile.html', {'form': form})


@login_required
@allowed_roles(['admin', 'doctor', 'receptionist'])
def all_patients(request):
    patients = PatientProfile.objects.all()
    return render(request, 'patients/all_patients.html', {'patients': patients})
