from django import forms
from hospital.models import Hospital, Department, Doctor, Patient
from accounts.models import User


class HospitalForm(forms.ModelForm):
    class Meta:
        model = Hospital
        fields = ["name", "address", "phone", "email", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Apollo Specialty Hospital"}),
            "address": forms.Textarea(attrs={"rows": 3, "placeholder": "Street, area, city, PIN code"}),
            "phone": forms.TextInput(attrs={"type": "tel", "placeholder": "+91 98765 43210"}),
            "email": forms.EmailInput(attrs={"placeholder": "contact@hospital.com"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Brief overview of facilities and specialties..."}),
        }


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ["hospital", "name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Cardiology"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Describe the department services and care focus..."}),
        }


class DoctorUserForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        required=False,
        help_text="Set a login password for this doctor account",
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone"]
        widgets = {
            "phone": forms.TextInput(attrs={"type": "tel", "placeholder": "+91 98765 43210"}),
            "email": forms.EmailInput(attrs={"placeholder": "doctor@hospitalcare.com"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["password"].required = False
            self.fields["password"].help_text = "Leave blank to keep current password"
        else:
            self.fields["password"].required = True
            self.fields["password"].help_text = "Required so the doctor can sign in"


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ["hospital", "department", "specialization", "qualification", "experience", "consultation_fee", "phone", "photo", "available"]
        widgets = {
            "specialization": forms.TextInput(attrs={"placeholder": "e.g. Interventional Cardiology"}),
            "qualification": forms.TextInput(attrs={"placeholder": "e.g. MBBS, MD, DM"}),
            "experience": forms.NumberInput(attrs={"min": 0, "step": 1, "placeholder": "0"}),
            "consultation_fee": forms.NumberInput(attrs={"min": 0, "step": "0.01", "placeholder": "500.00"}),
            "phone": forms.TextInput(attrs={"type": "tel", "placeholder": "+91 98765 43210"}),
            "photo": forms.FileInput(attrs={"accept": "image/*"}),
        }


class PatientUserForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        required=False,
        help_text="Set a login password for this patient account",
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone"]
        widgets = {
            "phone": forms.TextInput(attrs={"type": "tel", "placeholder": "+91 98765 43210"}),
            "email": forms.EmailInput(attrs={"placeholder": "patient@example.com"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["password"].required = False
            self.fields["password"].help_text = "Leave blank to keep current password"
        else:
            self.fields["password"].required = True
            self.fields["password"].help_text = "Required so the patient can sign in"


class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["date_of_birth", "gender", "blood_group", "address", "emergency_contact"]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "emergency_contact": forms.TextInput(attrs={"type": "tel", "placeholder": "Emergency phone number"}),
            "address": forms.Textarea(attrs={"rows": 3, "placeholder": "Residential address"}),
        }
