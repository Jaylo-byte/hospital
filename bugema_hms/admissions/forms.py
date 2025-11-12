from django import forms
from .models import Admission, Bed

class AdmissionForm(forms.ModelForm):
    class Meta:
        model = Admission
        fields = ('patient', 'doctor', 'bed', 'diagnosis', 'notes', 'bed_daily_rate')
        widgets = {
            'diagnosis': forms.Textarea(attrs={'rows':3}),
            'notes': forms.Textarea(attrs={'rows':3}),
            'bed_daily_rate': forms.NumberInput(attrs={'step':'0.01'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show free beds by default
        self.fields['bed'].queryset = Bed.objects.filter(is_occupied=False)
