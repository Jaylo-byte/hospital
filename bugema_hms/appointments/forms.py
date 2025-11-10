from django import forms
from .models import Appointment
from django.utils import timezone

class AppointmentForm(forms.ModelForm):
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True,
        label="Appointment Date"
    )
    time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time'}),
        required=True,
        label="Appointment Time"
    )
    reason = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Reason for appointment'}),
        required=False,
        label="Reason"
    )

    class Meta:
        model = Appointment
        fields = ('doctor', 'date', 'time', 'reason')

    def __init__(self, *args, **kwargs):
        # Optional: pass current user to limit doctor choices
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Only show doctors in dropdown
        self.fields['doctor'].queryset = self.fields['doctor'].queryset.filter(role='doctor')

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError("Appointment date cannot be in the past.")
        return date

    def clean_time(self):
        date = self.cleaned_data.get('date')
        time = self.cleaned_data['time']
        if date == timezone.localdate() and time <= timezone.localtime().time():
            raise forms.ValidationError("Appointment time must be in the future.")
        return time
