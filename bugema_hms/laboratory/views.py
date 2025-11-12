from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import LabTestRequest, LabResult, LabTestType
from .forms import LabTestRequestForm, LabResultForm
from accounts.decorators import allowed_roles
from notifications.models import Notification

# -----------------------------------
# Create a lab request (Doctor, Receptionist)
# -----------------------------------
@login_required
@allowed_roles(['doctor', 'receptionist'])
def create_lab_request(request):
    if request.method == 'POST':
        form = LabTestRequestForm(request.POST, user=request.user)
        if form.is_valid():
            lr = form.save(commit=False)
            lr.requested_by = request.user
            lr.set_price_from_type()
            lr.save()
            messages.success(request, "Lab test requested successfully.")

            # ✅ Notify patient
            Notification.objects.create(
                recipient=lr.patient.user,
                title="Lab Test Requested",
                message=f"Your lab test '{lr.test_type.test_name}' has been requested.",
                link=f"/laboratory/results/{lr.id}/"
            )

            return redirect('laboratory:list')
    else:
        form = LabTestRequestForm()
    return render(request, 'laboratory/request_form.html', {'form': form})

# -----------------------------------
# List lab requests (role-based)
# -----------------------------------
@login_required
def list_lab_requests(request):
    user = request.user
    if user.role == 'lab':
        qs = LabTestRequest.objects.all()
    elif user.role == 'doctor':
        qs = LabTestRequest.objects.filter(requested_by=user)
    elif user.role == 'patient':
        qs = LabTestRequest.objects.filter(patient__user=user)
    else:
        qs = LabTestRequest.objects.none()
    return render(request, 'laboratory/request_list.html', {'requests': qs})

# -----------------------------------
# View lab request details
# -----------------------------------
@login_required
def lab_request_detail(request, pk):
    lab_request = get_object_or_404(LabTestRequest, pk=pk)
    if request.user.role == 'patient' and lab_request.patient.user != request.user:
        messages.error(request, "Not authorized.")
        return redirect('laboratory:list')
    return render(request, 'laboratory/request_detail.html', {'lab_request': lab_request})

# -----------------------------------
# Enter lab result (Lab tech)
# -----------------------------------
@login_required
@allowed_roles(['lab'])
def enter_result(request, pk):
    lab_request = get_object_or_404(LabTestRequest, pk=pk)
    if request.method == 'POST':
        form = LabResultForm(request.POST, request.FILES)
        if form.is_valid():
            result = form.save(commit=False)
            result.lab_request = lab_request
            result.entered_by = request.user
            result.save()

            # mark request completed
            lab_request.status = 'completed'
            lab_request.date_completed = result.entered_at
            lab_request.save()

            # ✅ Notify patient about completion
            Notification.objects.create(
                recipient=lab_request.patient.user,
                title="Lab Test Completed",
                message=f"Your {lab_request.test_type.test_name} results are now available.",
                link=f"/laboratory/results/{lab_request.id}/"
            )

            messages.success(request, "Result saved and request marked completed.")
            return redirect('laboratory:detail', pk=pk)
    else:
        form = LabResultForm()
    return render(request, 'laboratory/enter_result.html', {'form': form, 'lab_request': lab_request})
