from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, TemplateView
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.contrib.auth import logout
from django.contrib import messages
from .forms import UserRegisterForm, UserUpdateForm, LoginForm
from .models import User

# -----------------------------
# Registration
# -----------------------------
class RegisterView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('accounts:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Account created successfully. You can now log in.')
        return response

# -----------------------------
# Login
# -----------------------------
class LoginView(DjangoLoginView):
    authentication_form = LoginForm
    template_name = 'accounts/login.html'

    def get_success_url(self):
        user = self.request.user
        if user.is_patient():
            return reverse_lazy('patients:dashboard')
        elif user.is_doctor():
            return reverse_lazy('appointments:doctor_dashboard')
        elif user.is_receptionist():
            return reverse_lazy('core:reception_dashboard')
        else:
            return reverse_lazy('core:admin_dashboard')

# -----------------------------
# Logout
# -----------------------------
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')

# -----------------------------
# Profile
# -----------------------------
class ProfileView(TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        return context

class ProfileEditView(UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('accounts:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Profile updated successfully.')
        return super().form_valid(form)
