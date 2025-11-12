from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from .models import Appointment
from .forms import AppointmentForm
from accounts.decorators import allowed_roles

# ---------------------------------------------------
# List of appointments (for both doctor & patient)
# ---------------------------------------------------
class AppointmentListView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        if user.role == 'doctor':
            appointments = Appointment.objects.filter(doctor=user)
        elif user.role == 'patient':
            appointments = Appointment.objects.filter(patient=user)
        else:
            appointments = Appointment.objects.all()
        return render(request, 'appointments/appointment_list.html', {'appointments': appointments})


# ---------------------------------------------------
# Create new appointment
# ---------------------------------------------------
class AppointmentCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = AppointmentForm(user=request.user)
        return render(request, 'appointments/appointment_form.html', {'form': form})

    def post(self, request):
        form = AppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user  # current logged-in patient
            appointment.status = 'pending'
            appointment.save()
            messages.success(request, "Appointment booked successfully! Await confirmation.")
            return redirect('appointments:list')
        messages.error(request, "Please correct the errors below.")
        return render(request, 'appointments/appointment_form.html', {'form': form})


# ---------------------------------------------------
# Appointment details (view more info)
# ---------------------------------------------------
class AppointmentDetailView(LoginRequiredMixin, View):
    def get(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if request.user != appointment.patient and request.user != appointment.doctor and request.user.role != 'admin':
            messages.error(request, "You are not authorized to view this appointment.")
            return redirect('appointments:list')
        return render(request, 'appointments/appointment_detail.html', {'appointment': appointment})


# ---------------------------------------------------
# Edit appointment (change time or doctor)
# ---------------------------------------------------
class AppointmentUpdateView(LoginRequiredMixin, View):
    def get(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if request.user != appointment.patient:
            messages.error(request, "You can only edit your own appointments.")
            return redirect('appointments:list')

        form = AppointmentForm(instance=appointment, user=request.user)
        return render(request, 'appointments/appointment_form.html', {'form': form, 'appointment': appointment})

    def post(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if request.user != appointment.patient:
            messages.error(request, "You can only edit your own appointments.")
            return redirect('appointments:list')

        form = AppointmentForm(request.POST, instance=appointment, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Appointment updated successfully.")
            return redirect('appointments:list')
        messages.error(request, "Please correct the errors below.")
        return render(request, 'appointments/appointment_form.html', {'form': form})


# ---------------------------------------------------
# Cancel appointment
# ---------------------------------------------------
class AppointmentCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        appointment = get_object_or_404(Appointment, pk=pk)
        if request.user != appointment.patient and request.user.role != 'admin':
            messages.error(request, "You are not authorized to cancel this appointment.")
            return redirect('appointments:list')

        appointment.status = 'cancelled'
        appointment.save()
        messages.info(request, "Appointment has been cancelled.")
        return redirect('appointments:list')
