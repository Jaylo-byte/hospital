from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    """
    Redirect users to their respective dashboards based on role.
    """
    user = request.user
    if user.role == 'admin':
        return redirect('core:admin_dashboard')
    elif user.role == 'doctor':
        return redirect('core:doctor_dashboard')
    elif user.role == 'patient':
        return redirect('core:patient_dashboard')
    elif user.role == 'pharmacist':
        return redirect('core:pharmacy_dashboard')
    elif user.role == 'lab':
        return redirect('core:lab_dashboard')
    elif user.role == 'receptionist':
        return redirect('core:receptionist_dashboard')
    else:
        return redirect('accounts:login')  # fallback if role unknown


# Optional: define simple dashboard views for each role
@login_required
def admin_dashboard(request):
    return render(request, 'core/admin_dashboard.html')

@login_required
def doctor_dashboard(request):
    return render(request, 'core/doctor_dashboard.html')

@login_required
def patient_dashboard(request):
    return render(request, 'core/patient_dashboard.html')

@login_required
def pharmacy_dashboard(request):
    return render(request, 'core/pharmacy_dashboard.html')

@login_required
def lab_dashboard(request):
    return render(request, 'core/lab_dashboard.html')

@login_required
def receptionist_dashboard(request):
    return render(request, 'core/receptionist_dashboard.html')
