from django import forms
from .models import LabTestRequest, LabResult, LabTestType

class LabTestRequestForm(forms.ModelForm):
    class Meta:
        model = LabTestRequest
        fields = ('patient', 'admission', 'test_type', 'test_name', 'notes', 'price')
        widgets = {
            'notes': forms.Textarea(attrs={'rows':3}),
            'test_name': forms.TextInput(attrs={'placeholder': 'E.g., Full Blood Count'}),
            'price': forms.NumberInput(attrs={'step':'0.01'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # If test_type chosen, hide manual name by JS on frontend; backend will fill price if left zero
        self.fields['test_type'].queryset = LabTestType.objects.all()
        # Optionally restrict patient choices (e.g., only existing patients)
        # self.fields['patient'].queryset = PatientProfile.objects.all()


class LabResultForm(forms.ModelForm):
    class Meta:
        model = LabResult
        fields = ('result_text', 'result_file')
        widgets = {
            'result_text': forms.Textarea(attrs={'rows':6}),
        }
