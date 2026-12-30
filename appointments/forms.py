from django import forms
from .models import Appointment, TimeSlot


class AppointmentForm(forms.ModelForm):

    class Meta:
        model = Appointment

        fields = [
            "appointment_date",
            "appointment_time",
            "reason",
        ]

        widgets = {

            "appointment_date": forms.DateInput(
                attrs={
                    "type": "date"
                }
            ),

            "appointment_time": forms.TimeInput(
                attrs={
                    "type": "time"
                }
            ),

            "reason": forms.Textarea(
                attrs={
                    "rows": 4
                }
            ),

        }


class TimeSlotForm(forms.ModelForm):

    class Meta:
        model = TimeSlot
        fields = ["day_of_week", "start_time", "end_time", "is_available"]
        widgets = {
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")
        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError("End time must be later than start time.")
        return cleaned_data